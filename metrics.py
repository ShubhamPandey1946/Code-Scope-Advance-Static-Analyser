# metrics.py
"""
Code metrics: lines of code, cyclomatic complexity per function, and summaries.

LOC counts non-empty, non-comment-only lines (after stripping // comments from line).
Cyclomatic complexity: 1 + decision points (if, while, for, case, &&, ||) per function.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from ast_nodes import (
    ASTNode,
    Assign,
    BinaryOp,
    Block,
    BreakStmt,
    CallExpr,
    ExprStmt,
    FunctionDef,
    IfStmt,
    Program,
    ReturnStmt,
    UnaryOp,
    VarDecl,
    WhileStmt,
)


@dataclass
class FunctionMetrics:
    """Per-function statistics."""

    name: str
    line_start: int = 0
    cyclomatic_complexity: int = 1
    statement_count: int = 0


@dataclass
class ProjectMetrics:
    """Whole-file metrics."""

    lines_of_code: int = 0
    total_lines: int = 0
    functions: List[FunctionMetrics] = field(default_factory=list)


def count_loc_source(source: str) -> tuple[int, int]:
    """
    Return (loc, total_lines).
    LOC = lines that are not empty after strip and not only // comment.
    """
    lines = source.splitlines()
    total = len(lines)
    loc = 0
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s.startswith("//"):
            continue
        # remove trailing // comment for classification
        code_part = s.split("//")[0].strip()
        if code_part:
            loc += 1
    return loc, total


def _count_decisions_in_expr(node: ASTNode) -> int:
    """Count && and || as extra decision points (McCabe-style)."""
    n = 0
    if isinstance(node, BinaryOp):
        if node.op in ("&&", "||"):
            n += 1
        n += _count_decisions_in_expr(node.left)
        n += _count_decisions_in_expr(node.right)
    elif isinstance(node, UnaryOp):
        n += _count_decisions_in_expr(node.operand)
    elif isinstance(node, CallExpr):
        for a in node.args:
            n += _count_decisions_in_expr(a)
    return n


def cyclomatic_function(func: FunctionDef) -> int:
    """
    Cyclomatic complexity: 1 + (if + while + && + ||).
    Each if/while adds 1; binary && and || in expressions add 1 each.
    """

    def walk_stmt(stmt: ASTNode) -> int:
        d = 0
        if isinstance(stmt, IfStmt):
            d += 1
            d += _count_decisions_in_expr(stmt.condition)
            d += walk_stmt(stmt.then_branch)
            if stmt.else_branch:
                d += walk_stmt(stmt.else_branch)
        elif isinstance(stmt, WhileStmt):
            d += 1
            d += _count_decisions_in_expr(stmt.condition)
            d += walk_stmt(stmt.body)
        elif isinstance(stmt, Block):
            for s in stmt.statements:
                d += walk_stmt(s)
        elif isinstance(stmt, (VarDecl, Assign, ReturnStmt, BreakStmt, ExprStmt)):
            if isinstance(stmt, VarDecl) and stmt.init:
                d += _count_decisions_in_expr(stmt.init)
            if isinstance(stmt, Assign):
                d += _count_decisions_in_expr(stmt.value)
            if isinstance(stmt, ExprStmt):
                d += _count_decisions_in_expr(stmt.expr)
            if isinstance(stmt, ReturnStmt) and stmt.value:
                d += _count_decisions_in_expr(stmt.value)
        return d

    base = 1
    return base + walk_stmt(func.body)


def build_function_metrics(program: Program, source: str) -> ProjectMetrics:
    """Compute LOC from source and per-function complexity from AST."""
    loc, total = count_loc_source(source)
    funcs: List[FunctionMetrics] = []
    for f in program.functions:
        cc = cyclomatic_function(f)
        # rough statement count
        sc = _count_statements(f.body)

        funcs.append(
            FunctionMetrics(
                name=f.name,
                line_start=_func_line(f),
                cyclomatic_complexity=cc,
                statement_count=sc,
            )
        )
    return ProjectMetrics(lines_of_code=loc, total_lines=total, functions=funcs)


def _func_line(f: FunctionDef) -> int:
    return f.line or f.body.line


def _count_statements(block: Block) -> int:
    n = 0
    for s in block.statements:
        n += 1
        if isinstance(s, Block):
            n += _count_statements(s)
        elif isinstance(s, IfStmt):
            n += _count_stmt_branch(s.then_branch)
            if s.else_branch:
                n += _count_stmt_branch(s.else_branch)
        elif isinstance(s, WhileStmt):
            n += _count_stmt_branch(s.body)
    return n


def _count_stmt_branch(stmt: ASTNode) -> int:
    if isinstance(stmt, Block):
        return _count_statements(stmt)
    return 1
