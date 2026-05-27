# main.py
"""
CodeScope Advanced Static Analyzer — entry point.

Usage:
  python main.py <file.c>

Pipeline:
read source → lexer → parser → AST → analysis → metrics → report → correction
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import time

from analyzer import AnalysisResult, analyze_program
from lexer import Lexer, LexerError
from metrics import ProjectMetrics, build_function_metrics
from parser import ParseError, parse_program
from reporter import print_report

# 🔥 NEW IMPORT
from fixer import fix_code


def analyze_code_structured(source: str) -> dict:
    """
    Run full pipeline and return structured result (for UI + correction).
    """
    start_time = time.time()

    try:
        # 🔹 PIPELINE
        tokens = Lexer(source).tokenize()
        program = parse_program(tokens)
        result = analyze_program(program)
        metrics = build_function_metrics(program, source)

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "performance": time.time() - start_time
        }

    # 🔹 SYMBOL EXTRACTION
    symbols_data = []
    for s in result.symbols:
        symbols_data.append({
            "name": s.name,
            "kind": s.kind.name,
            "initialized": s.initialized,
            "used": s.used,
            "line": s.decl_line,
            "scope": s.scope_level
        })

    # 🔹 ERRORS / WARNINGS
    errors = [i for i in result.issues if i.kind == "error"]
    warnings = [i for i in result.issues if i.kind == "warning"]

    # 🔥 PREPARE ISSUES FOR FIXER
    all_issues = [
        {"code": i.code, "message": i.message, "line": i.line}
        for i in result.issues
    ]

    # 🔥 GENERATE CORRECTED CODE
    corrected_code = fix_code(source, all_issues)

    # 🔹 SUGGESTIONS
    suggestions = []
    issue_codes = {i.code for i in result.issues}

    if "W_UNUSED" in issue_codes:
        suggestions.append("Remove unused variables to improve clarity.")
    if "W_HIGH_CC" in issue_codes:
        suggestions.append("Reduce cyclomatic complexity by splitting functions.")
    if "E_DIV_ZERO" in issue_codes:
        suggestions.append("Avoid division by zero.")
    if "W_INFINITE_LOOP" in issue_codes:
        suggestions.append("Ensure loops terminate properly.")
    if "W_MISSING_RETURN" in issue_codes:
        suggestions.append("Ensure all paths return a value.")

    if not result.issues:
        suggestions.append("Code looks clean!")

    # 🔹 METRICS FORMAT
    metrics_data = {
        "loc": metrics.lines_of_code,
        "total_lines": metrics.total_lines,
        "functions": [
            {
                "name": f.name,
                "line": f.line_start,
                "cc": f.cyclomatic_complexity,
                "statements": f.statement_count
            } for f in metrics.functions
        ]
    }

    return {
        "success": True,
        "errors": [{"code": i.code, "message": i.message, "line": i.line} for i in errors],
        "warnings": [{"code": i.code, "message": i.message, "line": i.line} for i in warnings],
        "metrics": metrics_data,
        "symbols": symbols_data,
        "suggestions": suggestions,
        "corrected_code": corrected_code,  # 🔥 NEW FEATURE
        "performance": time.time() - start_time
    }


# 🔹 CLI MODE (unchanged, optional use)
def analyze_code(source: str) -> tuple[AnalysisResult, ProjectMetrics, str | None]:
    try:
        tokens = Lexer(source).tokenize()
        program = parse_program(tokens)
        result = analyze_program(program)
        metrics = build_function_metrics(program, source)
        return result, metrics, None
    except (LexerError, ParseError) as e:
        return AnalysisResult(), ProjectMetrics(), str(e)


def main():
    parser = argparse.ArgumentParser(description="CodeScope Analyzer")
    parser.add_argument("source", help="C source file")
    args = parser.parse_args()

    path = Path(args.source)

    if not path.exists():
        print("File not found.")
        sys.exit(1)

    source = path.read_text()

    result, metrics, error = analyze_code(source)

    print_report(str(path), result, metrics, error)


if __name__ == "__main__":
    main()