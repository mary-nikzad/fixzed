from __future__ import annotations

import os
import random
from contextlib import contextmanager
from typing import Iterator

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

LOGO = r"""
 ███████╗██╗██╗  ██╗███████╗███████╗██████╗
 ██╔════╝██║╚██╗██╔╝╚══███╔╝██╔════╝██╔══██╗
 █████╗  ██║ ╚███╔╝   ███╔╝ █████╗  ██║  ██║
 ██╔══╝  ██║ ██╔██╗  ███╔╝  ██╔══╝  ██║  ██║
 ██║     ██║██╔╝ ██╗███████╗███████╗██████╔╝
 ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═════╝
"""

TAGLINE = "local intelligence · zero cloud · maximum detail"


def _splash_disabled() -> bool:
    return os.environ.get("FIXZED_NO_SPLASH", "").lower() in ("1", "true", "yes")


def splash(console: Console | None = None) -> None:
    if _splash_disabled():
        return
    c = console or Console()
    c.print()
    c.print(Text(LOGO, style="bold cyan"))
    c.print(Text(TAGLINE, style="dim italic"), justify="center")
    c.print()


@contextmanager
def review_session(
    console: Console,
    *,
    title: str = "Reviewing",
    total_files: int = 0,
) -> Iterator[tuple[Progress, int]]:
    """Lightweight progress — updates on file completion only (no Live redraw loop)."""
    progress = Progress(
        SpinnerColumn("line", style="cyan"),
        TextColumn("[bold cyan]{task.description}"),
        BarColumn(bar_width=36, complete_style="green", finished_style="bright_green"),
        TextColumn("{task.completed}/{task.total}"),
        TimeElapsedColumn(),
        console=console,
        transient=True,
        refresh_per_second=2,
    )
    task_id = progress.add_task(title, total=max(total_files, 1))
    with progress:
        yield progress, task_id


def status_table(model: str, host: str, available: list[str], ready: bool) -> Table:
    t = Table(title="fixzed status", border_style="cyan", show_header=False)
    t.add_column("key", style="dim")
    t.add_column("value")
    t.add_row("ollama", host)
    t.add_row("connection", "[green]online[/green]" if ready else "[red]offline[/red]")
    t.add_row("active model", f"[bold]{model}[/bold]" if ready else "—")
    if available:
        shown = ", ".join(available[:8])
        if len(available) > 8:
            shown += "…"
        t.add_row("installed", shown)
    return t


def tip_panel() -> Panel:
    tips = [
        "fixzed review --changed",
        "fixzed report -o review.md",
        "FIXZED_NO_SPLASH=1 for faster output",
    ]
    return Panel(Text(random.choice(tips), style="dim italic"), title="tip", border_style="dim")
