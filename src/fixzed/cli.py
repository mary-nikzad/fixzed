from __future__ import annotations

import sys
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Optional

import typer

from fixzed import __version__
from fixzed.config import FixzedConfig
from fixzed.help_text import COMMANDS_BRIEF

if TYPE_CHECKING:
    from rich.console import Console

# Plain Typer — Rich markup on every keystroke/help page causes terminal lag.
app = typer.Typer(
    name="fixzed",
    help="Local-first AI code reviewer (Ollama). Run: fixzed commands",
    no_args_is_help=False,
    rich_markup_mode=None,
    add_completion=False,
)


def _console() -> Console:
    from rich.console import Console

    return Console()


def _show_help() -> None:
    from fixzed.loader import splash

    splash(_console())
    print(COMMANDS_BRIEF)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", "-v", help="Show version"),
) -> None:
    if version:
        typer.echo(f"fixzed {__version__}")
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        _show_help()


@app.command("commands")
def commands_cmd() -> None:
    """Print all fixzed commands and common flags (plain text, fast)."""
    typer.echo(COMMANDS_BRIEF)


@app.command()
def init(
    model: str = typer.Option("qwen2.5-coder:7b", "--model", "-m", help="Default Ollama model"),
    host: str = typer.Option("http://127.0.0.1:11434", "--host", help="Ollama API URL"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Skip splash"),
) -> None:
    """Create ~/.config/fixzed/config.yaml with sensible defaults."""
    from fixzed.loader import splash
    from fixzed.ollama import OllamaClient, OllamaError

    c = _console()
    if not quiet:
        splash(c)
    cfg = FixzedConfig(model=model, ollama_host=host)
    path = cfg.save()
    c.print(f"[green]ok[/green] Config written to [bold]{path}[/bold]")
    client = OllamaClient(cfg)
    if client.ping():
        c.print("[green]ok[/green] Ollama is reachable")
        try:
            resolved = client.resolve_model(model)
            c.print(f"[green]ok[/green] Model resolved: [cyan]{resolved}[/cyan]")
        except OllamaError as e:
            c.print(f"[yellow]![/yellow] {e}")
    else:
        c.print(
            "[yellow]Ollama not running.[/yellow] Install from https://ollama.com then:\n"
            "  ollama serve\n"
            "  ollama pull qwen2.5-coder:7b"
        )


@app.command()
def status(
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Skip splash"),
) -> None:
    """Check Ollama connection and configured model."""
    from fixzed.loader import splash, status_table
    from fixzed.ollama import OllamaClient, OllamaError

    c = _console()
    if not quiet:
        splash(c)
    cfg = FixzedConfig.load()
    client = OllamaClient(cfg)
    ready = client.ping()
    available: list[str] = []
    model = "—"
    if ready:
        try:
            available = client.list_models()
            model = client.resolve_model()
        except OllamaError:
            pass
    c.print(status_table(model, cfg.ollama_host, available, ready))
    if not ready:
        c.print("\n[red]Cannot reach Ollama.[/red] Start it with: ollama serve")
        raise typer.Exit(1)


@app.command("models")
def models_cmd() -> None:
    """List models available in local Ollama."""
    from fixzed.ollama import OllamaClient

    cfg = FixzedConfig.load()
    client = OllamaClient(cfg)
    c = _console()
    if not client.ping():
        c.print("[red]Ollama offline[/red]")
        raise typer.Exit(1)
    for name in client.list_models():
        mark = " <- default" if name == cfg.model or cfg.model in name else ""
        c.print(f"  {name}{mark}")


class Depth(str, Enum):
    quick = "quick"
    standard = "standard"
    deep = "deep"


class ReportFormat(str, Enum):
    md = "md"
    json = "json"


@app.command()
def review(
    path: Path = typer.Argument(Path("."), help="File or directory to review"),
    changed: bool = typer.Option(False, "--changed", "-c", help="Only git-changed files"),
    git_base: str = typer.Option("HEAD", "--base", help="Git diff base ref"),
    depth: Depth = typer.Option(Depth.deep, "--depth", "-d", help="Review thoroughness"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Ollama model override"),
    no_cache: bool = typer.Option(False, "--no-cache", help="Skip review cache"),
    findings: int = typer.Option(25, "--findings", "-n", help="Max findings to print"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Skip splash"),
) -> None:
    """Run a detailed local code review."""
    from fixzed.loader import splash
    from fixzed.ollama import OllamaError
    from fixzed.reporter import print_findings, print_summary
    from fixzed.reviewer import ReviewEngine

    c = _console()
    if not quiet:
        splash(c)
    cfg = FixzedConfig.load()
    cfg.review_depth = depth.value
    _ensure_ollama(cfg, model, c)

    try:
        report = ReviewEngine(cfg, c).review_path(
            path,
            changed_only=changed,
            git_base=git_base,
            use_cache=not no_cache,
            model=model,
        )
    except (OllamaError, ValueError) as e:
        c.print(f"[red]Review failed:[/red] {e}")
        raise typer.Exit(1) from e

    print_summary(c, report)
    print_findings(c, report, limit=findings)


@app.command()
def report(
    path: Path = typer.Argument(Path("."), help="File or directory to review"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Report file path"),
    report_format: ReportFormat = typer.Option(
        ReportFormat.md, "--format", "-f", help="md or json"
    ),
    changed: bool = typer.Option(False, "--changed", "-c", help="Only git-changed files"),
    git_base: str = typer.Option("HEAD", "--base", help="Git diff base ref"),
    depth: Depth = typer.Option(Depth.deep, "--depth", "-d"),
    model: Optional[str] = typer.Option(None, "--model", "-m"),
    no_cache: bool = typer.Option(False, "--no-cache"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Skip splash"),
) -> None:
    """Generate and save a detailed review report."""
    from fixzed.loader import splash
    from fixzed.ollama import OllamaError
    from fixzed.reporter import print_summary, report_to_json, report_to_markdown
    from fixzed.reviewer import ReviewEngine

    c = _console()
    if not quiet:
        splash(c)
    cfg = FixzedConfig.load()
    cfg.review_depth = depth.value
    _ensure_ollama(cfg, model, c)

    try:
        result = ReviewEngine(cfg, c).review_path(
            path,
            changed_only=changed,
            git_base=git_base,
            use_cache=not no_cache,
            model=model,
        )
    except (OllamaError, ValueError) as e:
        c.print(f"[red]Report failed:[/red] {e}")
        raise typer.Exit(1) from e

    out_path = _resolve_output(path, output, report_format.value, cfg)
    body = (
        report_to_markdown(result)
        if report_format == ReportFormat.md
        else report_to_json(result)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(body, encoding="utf-8")

    print_summary(c, result)
    c.print(f"\n[green]ok[/green] Report saved: [bold]{out_path}[/bold]")


@app.command()
def fix(
    path: Path = typer.Argument(..., help="File to analyze for fixes"),
    issue: Optional[str] = typer.Option(None, "--issue", "-i", help="Describe the bug to fix"),
    model: Optional[str] = typer.Option(None, "--model", "-m"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Skip splash"),
) -> None:
    """Get focused bug-fix suggestions for a single file."""
    from fixzed.fixer import FixEngine
    from fixzed.loader import splash
    from fixzed.ollama import OllamaError

    c = _console()
    if not quiet:
        splash(c)
    cfg = FixzedConfig.load()
    _ensure_ollama(cfg, model, c)

    try:
        engine = FixEngine(cfg, c)
        result = engine.suggest_fix(path, issue=issue, model=model)
        engine.print_fix(result)
    except (OllamaError, ValueError) as e:
        c.print(f"[red]Fix failed:[/red] {e}")
        raise typer.Exit(1) from e


def _ensure_ollama(cfg: FixzedConfig, model: str | None, console: Console) -> None:
    from rich.panel import Panel

    from fixzed.ollama import OllamaClient, OllamaError

    client = OllamaClient(cfg)
    if not client.ping():
        console.print(
            Panel(
                "Ollama is not running locally.\n\n"
                "1. Install: https://ollama.com\n"
                "2. Start: ollama serve\n"
                "3. Pull: ollama pull qwen2.5-coder:7b\n"
                "4. Run: fixzed init",
                title="Local model required",
                border_style="red",
            )
        )
        raise typer.Exit(1)
    try:
        resolved = client.resolve_model(model)
        console.print(f"[dim]model[/dim] {resolved}")
    except OllamaError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1) from e


def _resolve_output(
    target: Path,
    output: Path | None,
    fmt: str,
    cfg: FixzedConfig,
) -> Path:
    if output:
        return output
    root = target.resolve()
    base_dir = root if root.is_dir() else root.parent
    report_dir = base_dir / cfg.report_dir
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    ext = "md" if fmt == "md" else "json"
    return report_dir / f"fixzed-report-{ts}.{ext}"


def run() -> None:
    try:
        app()
    except KeyboardInterrupt:
        typer.echo("\nInterrupted.", err=True)
        sys.exit(130)


if __name__ == "__main__":
    run()
