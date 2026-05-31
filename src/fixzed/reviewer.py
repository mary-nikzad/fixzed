from __future__ import annotations

import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from rich.console import Console
from rich.progress import Progress

from fixzed.collector import SourceFile, collect_files
from fixzed.config import FixzedConfig
from fixzed.loader import review_session
from fixzed.models import Finding, FileReview, ReviewReport, Severity
from fixzed.ollama import OllamaClient, OllamaError
from fixzed.prompts import REVIEW_SYSTEM, file_review_prompt, global_synthesis_prompt


def _severity(raw: str) -> Severity:
    try:
        return Severity(raw.lower())
    except ValueError:
        return Severity.MEDIUM


def _parse_findings(raw_list: list, default_file: str) -> list[Finding]:
    out: list[Finding] = []
    for item in raw_list or []:
        if not isinstance(item, dict):
            continue
        line = item.get("line")
        if line is not None:
            try:
                line = int(line)
            except (TypeError, ValueError):
                line = None
        out.append(
            Finding(
                file=item.get("file") or default_file,
                line=line,
                severity=_severity(str(item.get("severity", "medium"))),
                category=str(item.get("category", "general")),
                title=str(item.get("title", "Issue")),
                description=str(item.get("description", "")),
                suggestion=str(item.get("suggestion", "")),
                code_snippet=str(item.get("code_snippet", "")),
            )
        )
    return out


def _cache_path(config: FixzedConfig, root: Path, sf: SourceFile, model: str) -> Path:
    key = hashlib.sha256(f"{model}:{sf.content_hash}:{config.review_depth}".encode()).hexdigest()
    return root / config.cache_dir / f"{key}.json"


def _load_cache(path: Path) -> FileReview | None:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        return FileReview(
            path=data["path"],
            summary=data.get("summary", ""),
            findings=_parse_findings(data.get("findings", []), data["path"]),
            strengths=data.get("strengths", []),
            metrics=data.get("metrics", {}),
        )
    except (json.JSONDecodeError, KeyError):
        return None


def _save_cache(path: Path, review: FileReview) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "path": review.path,
        "summary": review.summary,
        "findings": [f.to_dict() for f in review.findings],
        "strengths": review.strengths,
        "metrics": review.metrics,
    }
    path.write_text(json.dumps(payload, indent=2))


class ReviewEngine:
    def __init__(self, config: FixzedConfig, console: Console | None = None):
        self.config = config
        self.console = console or Console()
        self.client = OllamaClient(config)

    def review_path(
        self,
        target: Path,
        *,
        changed_only: bool = False,
        git_base: str = "HEAD",
        use_cache: bool = True,
        model: str | None = None,
    ) -> ReviewReport:
        start = time.perf_counter()
        root = target.resolve()
        model_name = self.client.resolve_model(model)

        files = collect_files(
            target,
            self.config,
            changed_only=changed_only,
            git_base=git_base,
        )
        if not files:
            raise ValueError("No reviewable source files found for the given target.")

        cache_root = root if root.is_dir() else root.parent
        file_reviews: list[FileReview] = []

        with review_session(self.console, title="Analyzing files", total_files=len(files)) as (progress, task_id):

            def review_one(sf: SourceFile) -> FileReview:
                cache_file = _cache_path(self.config, cache_root, sf, model_name)
                if use_cache:
                    cached = _load_cache(cache_file)
                    if cached:
                        return cached

                prompt = file_review_prompt(
                    sf.rel, sf.language, sf.content, self.config.review_depth
                )
                raw = self.client.generate(prompt, system=REVIEW_SYSTEM, model=model_name)
                data = self.client.parse_json_response(raw)
                fr = FileReview(
                    path=sf.rel,
                    summary=str(data.get("summary", "")),
                    findings=_parse_findings(data.get("findings", []), sf.rel),
                    strengths=[str(s) for s in data.get("strengths", [])],
                    metrics={"quality_score": data.get("quality_score")},
                )
                if sf.truncated:
                    fr.findings.append(
                        Finding(
                            file=sf.rel,
                            line=None,
                            severity=Severity.INFO,
                            category="meta",
                            title="File truncated for review",
                            description="Source exceeded max_file_bytes; review may be incomplete.",
                            suggestion="Split large files or raise max_file_bytes in ~/.config/fixzed/config.yaml",
                        )
                    )
                _save_cache(cache_file, fr)
                return fr

            workers = min(self.config.max_workers, len(files))
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(review_one, sf): sf for sf in files}
                for fut in as_completed(futures):
                    file_reviews.append(fut.result())
                    progress.update(task_id, advance=1)

        file_reviews.sort(key=lambda r: r.path)
        summaries = [
            (fr.path, fr.summary, fr.score) for fr in file_reviews
        ]

        self.console.print("[cyan]Synthesizing global review…[/cyan]")
        synth_prompt = global_synthesis_prompt(
            str(target), summaries, self.config.review_depth
        )
        synth_raw = self.client.generate(synth_prompt, system=REVIEW_SYSTEM, model=model_name)
        synth = self.client.parse_json_response(synth_raw)

        report = ReviewReport(
            target=str(target),
            model=model_name,
            files_reviewed=len(file_reviews),
            file_reviews=file_reviews,
            executive_summary=str(synth.get("executive_summary", "")),
            global_findings=_parse_findings(synth.get("global_findings", []), ""),
            recommendations=[str(r) for r in synth.get("recommendations", [])],
            duration_seconds=time.perf_counter() - start,
        )
        return report
