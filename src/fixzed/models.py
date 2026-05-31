from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

    @property
    def rank(self) -> int:
        return {
            Severity.CRITICAL: 0,
            Severity.HIGH: 1,
            Severity.MEDIUM: 2,
            Severity.LOW: 3,
            Severity.INFO: 4,
        }[self]


@dataclass
class Finding:
    file: str
    line: int | None
    severity: Severity
    category: str
    title: str
    description: str
    suggestion: str = ""
    code_snippet: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "file": self.file,
            "line": self.line,
            "severity": self.severity.value,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "suggestion": self.suggestion,
            "code_snippet": self.code_snippet,
        }


@dataclass
class FileReview:
    path: str
    summary: str
    findings: list[Finding] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def score(self) -> int | None:
        raw = self.metrics.get("quality_score")
        return int(raw) if raw is not None else None


@dataclass
class ReviewReport:
    target: str
    model: str
    files_reviewed: int
    file_reviews: list[FileReview] = field(default_factory=list)
    executive_summary: str = ""
    global_findings: list[Finding] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    duration_seconds: float = 0.0

    @property
    def all_findings(self) -> list[Finding]:
        out: list[Finding] = list(self.global_findings)
        for fr in self.file_reviews:
            out.extend(fr.findings)
        return sorted(out, key=lambda f: (f.severity.rank, f.file, f.line or 0))

    def counts_by_severity(self) -> dict[str, int]:
        counts: dict[str, int] = {s.value: 0 for s in Severity}
        for f in self.all_findings:
            counts[f.severity.value] += 1
        return counts
