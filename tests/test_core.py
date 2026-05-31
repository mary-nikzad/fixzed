from pathlib import Path

from fixzed.collector import collect_files
from fixzed.config import FixzedConfig
from fixzed.models import Finding, ReviewReport, Severity
from fixzed.ollama import OllamaClient
from fixzed.reporter import report_to_markdown


def test_severity_sort():
    findings = [
        Finding("a.py", 1, Severity.LOW, "bug", "l", "d"),
        Finding("a.py", 2, Severity.CRITICAL, "bug", "c", "d"),
    ]
    report = ReviewReport(".", "test", 1, global_findings=findings)
    ordered = report.all_findings
    assert ordered[0].severity == Severity.CRITICAL


def test_collect_single_file(tmp_path: Path):
    f = tmp_path / "main.py"
    f.write_text("def hello():\n    return 1\n")
    cfg = FixzedConfig()
    files = collect_files(f, cfg)
    assert len(files) == 1
    assert files[0].rel.endswith("main.py")


def test_parse_json_with_fence():
    raw = '```json\n{"summary": "ok", "findings": []}\n```'
    data = OllamaClient.parse_json_response(raw)
    assert data["summary"] == "ok"


def test_markdown_report():
    report = ReviewReport(
        target="src",
        model="test",
        files_reviewed=1,
        executive_summary="Looks good overall.",
        recommendations=["Add tests"],
    )
    md = report_to_markdown(report)
    assert "fixzed Code Review Report" in md
    assert "Looks good overall" in md
