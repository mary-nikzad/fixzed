from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass
from pathlib import Path

from pathspec import PathSpec
from pathspec.patterns import GitWildMatchPattern

from fixzed.config import FixzedConfig

LANGUAGE_MAP = {
    ".py": "python", ".js": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript", ".go": "go",
    ".rs": "rust", ".java": "java", ".kt": "kotlin",
    ".swift": "swift", ".c": "c", ".h": "c", ".cpp": "cpp",
    ".cs": "csharp", ".rb": "ruby", ".php": "php",
    ".sh": "shell", ".sql": "sql", ".vue": "vue",
    ".dart": "dart", ".scala": "scala", ".md": "markdown",
    ".yaml": "yaml", ".yml": "yaml", ".json": "json",
}


@dataclass
class SourceFile:
    path: Path
    rel: str
    language: str
    content: str
    truncated: bool
    content_hash: str


def _build_ignore_spec(config: FixzedConfig, root: Path) -> PathSpec:
    patterns = list(config.ignore_patterns)
    gitignore = root / ".gitignore"
    if gitignore.exists():
        patterns.extend(
            line.strip()
            for line in gitignore.read_text(errors="ignore").splitlines()
            if line.strip() and not line.strip().startswith("#")
        )
    return PathSpec.from_lines(GitWildMatchPattern, patterns)


def _language(path: Path) -> str:
    return LANGUAGE_MAP.get(path.suffix.lower(), path.suffix.lstrip(".") or "text")


def _read_file(path: Path, max_bytes: int) -> tuple[str, bool]:
    raw = path.read_bytes()
    truncated = len(raw) > max_bytes
    if truncated:
        raw = raw[:max_bytes]
    try:
        return raw.decode("utf-8"), truncated
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), truncated


def git_changed_files(root: Path, base: str = "HEAD") -> list[Path] | None:
    try:
        r = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", base],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if r.returncode != 0:
            staged = subprocess.run(
                ["git", "-C", str(root), "diff", "--cached", "--name-only"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if staged.returncode != 0:
                return None
            names = staged.stdout.strip().splitlines()
        else:
            names = r.stdout.strip().splitlines()
            if not names:
                unstaged = subprocess.run(
                    ["git", "-C", str(root), "diff", "--name-only"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                names = unstaged.stdout.strip().splitlines()
        return [root / n for n in names if n]
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def collect_files(
    target: Path,
    config: FixzedConfig,
    *,
    changed_only: bool = False,
    git_base: str = "HEAD",
    explicit_files: list[Path] | None = None,
) -> list[SourceFile]:
    root = target.resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")

    spec = _build_ignore_spec(config, root if root.is_dir() else root.parent)
    candidates: list[Path] = []

    if explicit_files:
        candidates = [p.resolve() for p in explicit_files]
    elif root.is_file():
        candidates = [root]
    elif changed_only:
        git_paths = git_changed_files(root, git_base)
        if git_paths is None:
            raise ValueError("Not a git repository (or git unavailable). Drop --changed or run from a repo.")
        candidates = [p for p in git_paths if p.is_file()]
        if not candidates:
            raise ValueError("No changed source files match fixzed filters.")

    if not explicit_files and root.is_dir() and not changed_only:
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            rel = str(p.relative_to(root))
            if spec.match_file(rel):
                continue
            if p.suffix.lower() not in config.extensions:
                continue
            candidates.append(p)

    candidates = sorted(set(candidates))[: config.max_files_per_run]
    out: list[SourceFile] = []

    for path in candidates:
        if not path.is_file():
            continue
        rel = str(path.relative_to(root)) if root.is_dir() and path.is_relative_to(root) else str(path)
        if spec.match_file(rel):
            continue
        if path.suffix.lower() not in config.extensions:
            continue
        content, truncated = _read_file(path, config.max_file_bytes)
        if not content.strip():
            continue
        h = hashlib.sha256(content.encode()).hexdigest()[:16]
        out.append(
            SourceFile(
                path=path,
                rel=rel,
                language=_language(path),
                content=content,
                truncated=truncated,
                content_hash=h,
            )
        )
    return out
