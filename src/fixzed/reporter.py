from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from fixzed.models import Finding, ReviewReport, Severity


SEVERITY_STYLE = {
    Severity.CRITICAL: "bold white on red",
    Severity.HIGH: "bold red",
    Severity.MEDIUM: "yellow",
    Severity.LOW: "dim cyan",
    Severity.INFO: "dim",
}


def _format_finding(f: Finding) -> str:
    loc = f"{f.file}:{f.line}" if f.line else f.file
    lines = [
        f"### [{f.severity.value.upper()}] {f.title}",
        f"**Location:** `{loc}` · **Category:** {f.category}",
        "",
        f.description,
    ]
    if f.suggestion:
        lines.extend(["", f"**Suggestion:** {f.suggestion}"])
    if f.code_snippet:
        lines.extend(["", "```", f.code_snippet.strip(), "```"])
    return "\n".join(lines)


def report_to_markdown(report: ReviewReport) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    counts = report.counts_by_severity()
    parts = [
        f"# fixzed Code Review Report",
        "",
        f"**Target:** `{report.target}`  ",
        f"**Model:** `{report.model}`  ",
        f"**Files reviewed:** {report.files_reviewed}  ",
        f"**Duration:** {report.duration_seconds:.1f}s  ",
        f"**Generated:** {ts}",
        "",
        "## Executive Summary",
        "",
        report.executive_summary or "_No summary provided._",
        "",
        "## Severity Overview",
        "",
        "| Severity | Count |",
        "|----------|-------|",
    ]
    for sev in Severity:
        parts.append(f"| {sev.value} | {counts[sev.value]} |")
    parts.extend(["", "## Recommendations", ""])
    if report.recommendations:
        for i, rec in enumerate(report.recommendations, 1):
            parts.append(f"{i}. {rec}")
    else:
        parts.append("_None._")

    parts.extend(["", "## Per-File Summaries", ""])
    for fr in report.file_reviews:
        score = fr.score if fr.score is not None else "—"
        parts.append(f"### `{fr.path}` (score: {score})")
        parts.append("")
        parts.append(fr.summary or "_No summary._")
        if fr.strengths:
            parts.append("")
            parts.append("**Strengths:**")
            for s in fr.strengths:
                parts.append(f"- {s}")
        parts.append("")

    parts.extend(["", "## All Findings", ""])
    for f in report.all_findings:
        parts.append(_format_finding(f))
        parts.append("")

    return "\n".join(parts)


def report_to_json(report: ReviewReport) -> str:
    payload = {
        "target": report.target,
        "model": report.model,
        "files_reviewed": report.files_reviewed,
        "duration_seconds": report.duration_seconds,
        "executive_summary": report.executive_summary,
        "recommendations": report.recommendations,
        "counts": report.counts_by_severity(),
        "file_reviews": [
            {
                "path": fr.path,
                "summary": fr.summary,
                "score": fr.score,
                "strengths": fr.strengths,
                "findings": [x.to_dict() for x in fr.findings],
            }
            for fr in report.file_reviews
        ],
        "global_findings": [f.to_dict() for f in report.global_findings],
    }
    return json.dumps(payload, indent=2)


def print_summary(console: Console, report: ReviewReport) -> None:
    counts = report.counts_by_severity()
    table = Table(title="Review complete", border_style="bright_green", show_header=True)
    table.add_column("Severity", style="bold")
    table.add_column("Count", justify="right")
    for sev in Severity:
        if counts[sev.value]:
            table.add_row(Text(sev.value.upper(), style=SEVERITY_STYLE[sev]), str(counts[sev.value]))

    console.print()
    console.print(Panel(report.executive_summary[:1200], title="Executive Summary", border_style="cyan"))
    console.print(table)
    console.print(f"[dim]Reviewed {report.files_reviewed} files in {report.duration_seconds:.1f}s using {report.model}[/dim]")


def print_findings(console: Console, report: ReviewReport, limit: int = 25) -> None:
    findings = report.all_findings[:limit]
    for f in findings:
        loc = f"{f.file}:{f.line}" if f.line else f.file
        console.print(
            f"[{SEVERITY_STYLE[f.severity].split()[-1] if 'on' not in SEVERITY_STYLE[f.severity] else 'red'}]"
            f"[bold]{f.severity.value.upper()}[/bold] {f.title} [dim]({loc})[/dim]"
        )
        console.print(f"  {f.description[:200]}{'…' if len(f.description) > 200 else ''}")
    if len(report.all_findings) > limit:
        console.print(f"[dim]… and {len(report.all_findings) - limit} more (see report)[/dim]")
