from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from fixzed.collector import collect_files
from fixzed.config import FixzedConfig
from fixzed.ollama import OllamaClient
from fixzed.prompts import FIX_SYSTEM, fix_prompt


@dataclass
class FixResult:
    path: str
    analysis: str
    confidence: str
    patch: str
    explanation: str
    risks: str
    model: str


class FixEngine:
    def __init__(self, config: FixzedConfig, console: Console | None = None):
        self.config = config
        self.console = console or Console()
        self.client = OllamaClient(config)

    def suggest_fix(
        self,
        target: Path,
        *,
        issue: str | None = None,
        model: str | None = None,
    ) -> FixResult:
        files = collect_files(target, self.config)
        if not files:
            raise ValueError("No reviewable file at target.")
        sf = files[0]
        model_name = self.client.resolve_model(model)
        prompt = fix_prompt(sf.rel, sf.content, issue)
        raw = self.client.generate(prompt, system=FIX_SYSTEM, model=model_name)
        data = self.client.parse_json_response(raw)
        return FixResult(
            path=sf.rel,
            analysis=str(data.get("analysis", "")),
            confidence=str(data.get("confidence", "medium")),
            patch=str(data.get("patch", "")),
            explanation=str(data.get("explanation", "")),
            risks=str(data.get("risks", "")),
            model=model_name,
        )

    def print_fix(self, result: FixResult) -> None:
        c = self.console
        c.print()
        c.print(Panel(f"[bold]{result.path}[/bold] · model [cyan]{result.model}[/cyan] · confidence [yellow]{result.confidence}[/yellow]", title="fixzed fix", border_style="green"))
        c.print(Panel(result.analysis, title="Analysis", border_style="blue"))
        if result.patch:
            lang = "diff" if result.patch.startswith("---") or "@@" in result.patch else "text"
            c.print(Panel(Syntax(result.patch, lang, theme="monokai", line_numbers=True), title="Suggested patch", border_style="green"))
        c.print(Panel(result.explanation, title="Why this works", border_style="cyan"))
        if result.risks:
            c.print(Panel(result.risks, title="Verify after applying", border_style="yellow"))
