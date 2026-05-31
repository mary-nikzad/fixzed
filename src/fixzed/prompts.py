from __future__ import annotations

import json

REVIEW_SYSTEM = """You are fixzed, an elite staff engineer performing code review.
Be exhaustive, precise, and actionable. Never hallucinate issues not supported by the code.
Output ONLY valid JSON matching the schema. No markdown fences."""

FILE_REVIEW_SCHEMA = {
    "summary": "2-4 sentence overview of this file",
    "quality_score": "integer 0-100",
    "strengths": ["list of positive observations"],
    "findings": [
        {
            "line": "integer or null",
            "severity": "critical|high|medium|low|info",
            "category": "security|bug|performance|logic|style|maintainability|testing|docs",
            "title": "short title",
            "description": "detailed explanation with reasoning",
            "suggestion": "concrete fix or improvement",
            "code_snippet": "relevant snippet if applicable",
        }
    ],
}

GLOBAL_REVIEW_SCHEMA = {
    "executive_summary": "paragraph for the whole change set",
    "global_findings": [
        {
            "file": "path or empty for repo-wide",
            "line": "integer or null",
            "severity": "critical|high|medium|low|info",
            "category": "string",
            "title": "string",
            "description": "string",
            "suggestion": "string",
        }
    ],
    "recommendations": ["ordered list of next steps"],
}


def file_review_prompt(path: str, language: str, content: str, depth: str) -> str:
    depth_guide = {
        "quick": "Focus on critical bugs and security only. Max 5 findings.",
        "standard": "Cover bugs, security, and major maintainability issues.",
        "deep": "Full staff-level review: edge cases, concurrency, API contracts, tests, perf, security, naming, architecture within file scope.",
    }[depth]
    return f"""Review this source file.

File: {path}
Language hint: {language}
Depth: {depth} — {depth_guide}

```source
{content}
```

Respond with JSON:
{json.dumps(FILE_REVIEW_SCHEMA, indent=2)}"""


def global_synthesis_prompt(
    target: str,
    file_summaries: list[tuple[str, str, int | None]],
    depth: str,
) -> str:
    blocks = "\n".join(
        f"- {p}: score={score}, summary={summary[:400]}"
        for p, summary, score in file_summaries
    )
    return f"""Synthesize a holistic code review for target: {target}
Depth: {depth}

Per-file summaries:
{blocks}

Respond with JSON:
{json.dumps(GLOBAL_REVIEW_SCHEMA, indent=2)}"""


FIX_SYSTEM = """You are fixzed fix mode. Propose minimal, correct patches for clear bugs.
Output ONLY valid JSON. No markdown fences."""

FIX_SCHEMA = {
    "analysis": "what is wrong",
    "confidence": "high|medium|low",
    "patch": "unified diff or replacement block developers can apply",
    "explanation": "why this fix is correct",
    "risks": "what to verify after applying",
}


def fix_prompt(path: str, content: str, issue: str | None) -> str:
    issue_line = f"\nFocus on: {issue}" if issue else ""
    return f"""Analyze and fix bugs in this file.{issue_line}

File: {path}

```source
{content}
```

Respond with JSON:
{json.dumps(FIX_SCHEMA, indent=2)}"""
