# reporter.py
"""
Formatted analysis report for terminal output.

Aggregates lexer/parser errors, analyzer diagnostics, and metrics into a
single professional report with sections for errors, warnings, and metrics.
"""

from __future__ import annotations

from typing import List, Optional, TextIO

from analyzer import AnalysisResult
from metrics import ProjectMetrics


def _banner(title: str, width: int = 64) -> str:
    line = "=" * width
    return f"{line}\n {title}\n{line}"


def format_report(
    source_path: str,
    result: AnalysisResult,
    metrics: ProjectMetrics,
    parse_error: Optional[str] = None,
) -> str:
    """Build full multi-section report string."""
    lines: List[str] = []
    lines.append(_banner("CodeScope Advanced Static Analyzer"))
    lines.append(f"Source file: {source_path}")
    lines.append("")

    if parse_error:
        lines.append("--- Parse / Lex Error ---")
        lines.append(parse_error)
        lines.append("")
        return "\n".join(lines)

    errors = [i for i in result.issues if i.kind == "error"]
    warns = [i for i in result.issues if i.kind == "warning"]

    lines.append("--- Errors ---")
    if not errors:
        lines.append("  (none)")
    else:
        for e in sorted(errors, key=lambda x: (x.line, x.code)):
            lines.append(f"  Line {e.line:4d}  [{e.code}]  {e.message}")

    lines.append("")
    lines.append("--- Warnings ---")
    if not warns:
        lines.append("  (none)")
    else:
        for w in sorted(warns, key=lambda x: (x.line, x.code)):
            lines.append(f"  Line {w.line:4d}  [{w.code}]  {w.message}")

    lines.append("")
    lines.append(_banner("Code Metrics", width=64))
    lines.append(f"  Lines of code (non-empty, non-comment): {metrics.lines_of_code}")
    lines.append(f"  Total physical lines:                  {metrics.total_lines}")
    lines.append("")
    lines.append("  Per-function statistics:")
    lines.append(
        f"    {'Function':<24} {'Start':>8} {'Statements':>12} {'Cyclomatic':>12}"
    )
    for fm in metrics.functions:
        lines.append(
            f"    {fm.name:<24} {fm.line_start:>8} {fm.statement_count:>12} {fm.cyclomatic_complexity:>12}"
        )

    lines.append("")
    summary = (
        f"Summary: {len(errors)} error(s), {len(warns)} warning(s)."
    )
    lines.append(summary)
    lines.append("=" * 64)
    return "\n".join(lines)


def print_report(
    source_path: str,
    result: AnalysisResult,
    metrics: ProjectMetrics,
    parse_error: Optional[str] = None,
    file: Optional[TextIO] = None,
) -> None:
    """Print report to stdout or another text stream."""
    print(
        format_report(source_path, result, metrics, parse_error),
        file=file,
    )
