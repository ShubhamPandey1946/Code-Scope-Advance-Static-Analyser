# analyzer.py
"""
Static analysis engine: semantic checks over the AST and symbol table.

Detects use-before-init, redeclaration, division by zero (constant),
infinite loops without break, unreachable code after return, unused variables,
call arity mismatch, missing return on all paths, scope shadowing, and
cyclomatic complexity threshold (reported via metrics / reporter).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from ast_nodes import (
    Assign,
    BinaryOp,
    Block,
    BreakStmt,
    CallExpr,
    ExprStmt,
    FunctionDef,
    Identifier,
    IfStmt,
    Literal,
    Program,
    ReturnStmt,
    Statement,
    UnaryOp,
    VarDecl,
    WhileStmt,
)
from metrics import cyclomatic_function
from symbol_table import SymbolKind, SymbolTable


@dataclass
class Issue:
    """Single diagnostic message."""

    kind: str  # "error" | "warning"
    code: str
    message: str
    line: int


@dataclass
class AnalysisResult:
    """Collected diagnostics and auxiliary facts."""

    issues: List[Issue] = field(default_factory=list)
    function_param_counts: Dict[str, int] = field(default_factory=dict)
    symbols: List[Symbol] = field(default_factory=list)


class StaticAnalyzer:
    """
    Multi-pass semantic analyzer: symbol resolution, dataflow-style flags,
    and control-flow checks.
    """

    def __init__(self, program: Program) -> None:
        self._program = program
        self._func_map: Dict[str, FunctionDef] = {
            f.name: f for f in program.functions
        }
        self._table = SymbolTable()
        self._issues: List[Issue] = []
        self._symbols: List[Symbol] = []
        self._loop_depth = 0
        self._current_func: Optional[FunctionDef] = None

    def analyze(self) -> AnalysisResult:
        """Run all checks and return structured results."""
        self._issues = []
        self._symbols = []
        # Register function names (for forward calls)
        for f in self._program.functions:
            if f.name in self._func_map and self._func_map[f.name] is not f:
                pass  # duplicate handled below
        # Duplicate function definitions
        seen: Set[str] = set()
        for f in self._program.functions:
            if f.name in seen:
                self._add(
                    "error",
                    "E_DUP_FUNC",
                    f"duplicate definition of function '{f.name}'",
                    f.line,
                )
            seen.add(f.name)

        for f in self._program.functions:
            self._analyze_function(f)

        func_counts = {fn.name: len(fn.params) for fn in self._program.functions}
        return AnalysisResult(
            issues=self._issues,
            function_param_counts=func_counts,
            symbols=self._symbols,
        )

    def _add(self, kind: str, code: str, message: str, line: int) -> None:
        self._issues.append(Issue(kind=kind, code=code, message=message, line=line))

    def _analyze_function(self, func: FunctionDef) -> None:
        self._current_func = func
        self._table = SymbolTable()
        self._table.push_scope()
        for p in func.params:
            try:
                sym = self._table.declare(
                    p, SymbolKind.PARAM, func.line, initialized=True
                )
                self._symbols.append(sym)
            except ValueError:
                self._add(
                    "error",
                    "E_REDECL",
                    f"parameter '{p}' duplicated in function '{func.name}'",
                    func.line,
                )

        self._analyze_block(func.body, is_function_body=True)
        self._report_unused_current_scope()
        self._table.pop_scope()

        # Missing return on all paths
        if not self._stmt_always_returns(func.body):
            self._add(
                "warning",
                "W_MISSING_RETURN",
                f"function '{func.name}' does not return on all code paths",
                func.line,
            )

        # Cyclomatic complexity warning (threshold 10) — line reported at function
        cc = cyclomatic_function(func)
        if cc >= 10:
            self._add(
                "warning",
                "W_HIGH_CC",
                f"function '{func.name}' has cyclomatic complexity {cc} (>= 10)",
                func.line,
            )

        self._current_func = None

    def _analyze_block(self, block: Block, is_function_body: bool = False) -> None:
        if not is_function_body:
            self._table.push_scope()

        unreachable = False
        for stmt in block.statements:
            if unreachable:
                self._add(
                    "warning",
                    "W_UNREACHABLE",
                    "unreachable code after return",
                    self._stmt_line(stmt),
                )
            self._analyze_statement(stmt)
            if isinstance(stmt, ReturnStmt):
                unreachable = True

        if not is_function_body:
            self._report_unused_current_scope()
            self._table.pop_scope()

    def _report_unused_current_scope(self) -> None:
        """Before leaving a block scope, warn on unused locals."""
        scope = self._table.symbols_in_current_scope()
        for name, sym in list(scope.items()):
            if sym.kind in (SymbolKind.INT, SymbolKind.PARAM) and not sym.used:
                self._add(
                    "warning",
                    "W_UNUSED",
                    f"unused variable '{name}'",
                    sym.decl_line,
                )

    def _analyze_statement(self, stmt: Statement) -> None:
        """Analyze a single statement and nested constructs."""
        if isinstance(stmt, VarDecl):
            self._analyze_var_decl(stmt)
        elif isinstance(stmt, Assign):
            self._analyze_assign(stmt)
        elif isinstance(stmt, IfStmt):
            self._analyze_if(stmt)
        elif isinstance(stmt, WhileStmt):
            self._analyze_while(stmt)
        elif isinstance(stmt, ReturnStmt):
            if stmt.value:
                self._analyze_expr(stmt.value)
        elif isinstance(stmt, BreakStmt):
            if self._loop_depth == 0:
                self._add(
                    "error",
                    "E_BREAK",
                    "'break' outside of loop",
                    stmt.line,
                )
        elif isinstance(stmt, ExprStmt):
            self._analyze_expr(stmt.expr)
        elif isinstance(stmt, Block):
            self._analyze_block(stmt, is_function_body=False)

    def _analyze_var_decl(self, decl: VarDecl) -> None:
        outer = self._table.lookup_outer_scopes(decl.name)
        if outer is not None:
            self._add(
                "warning",
                "W_SHADOW",
                f"declaration of '{decl.name}' shadows an outer symbol (scope leakage risk)",
                decl.line,
            )
        try:
            init = decl.init is not None
            sym = self._table.declare(
                decl.name,
                SymbolKind.INT,
                decl.line,
                initialized=init,
            )
            self._symbols.append(sym)
        except ValueError:
            self._add(
                "error",
                "E_REDECL",
                f"redeclaration of variable '{decl.name}' in the same scope",
                decl.line,
            )
            return
        if decl.init:
            self._analyze_expr(decl.init)
            s2 = self._table.lookup(decl.name)
            if s2:
                s2.initialized = True

    def _analyze_assign(self, a: Assign) -> None:
        self._analyze_expr(a.value)
        sym = self._table.lookup(a.name)
        if sym is None:
            self._add(
                "error",
                "E_UNDEF",
                f"assignment to undefined variable '{a.name}'",
                a.line,
            )
            return
        sym.initialized = True

    def _analyze_if(self, s: IfStmt) -> None:
        self._analyze_expr(s.condition)
        self._analyze_statement(s.then_branch)
        if s.else_branch:
            self._analyze_statement(s.else_branch)

    def _analyze_while(self, w: WhileStmt) -> None:
        self._analyze_expr(w.condition)
        # Infinite loop: constant true and no break in body
        if self._expr_const_truthy(w.condition) and not self._stmt_contains_break(
            w.body
        ):
            self._add(
                "warning",
                "W_INFINITE_LOOP",
                "possible infinite loop: while condition is always true and no break",
                w.line,
            )
        self._loop_depth += 1
        self._analyze_statement_nested_body(w.body)
        self._loop_depth -= 1

    def _analyze_statement_nested_body(self, stmt: Statement) -> None:
        if isinstance(stmt, Block):
            self._analyze_block(stmt, is_function_body=False)
        else:
            self._analyze_statement(stmt)

    def _analyze_expr(self, expr) -> None:
        if isinstance(expr, Literal):
            return
        if isinstance(expr, Identifier):
            sym = self._table.lookup(expr.name)
            if sym is None:
                self._add(
                    "error",
                    "E_UNDEF",
                    f"use of undefined identifier '{expr.name}'",
                    expr.line,
                )
                return
            sym.used = True
            if not sym.initialized:
                self._add(
                    "error",
                    "E_USE_BEFORE_INIT",
                    f"variable '{expr.name}' may be used before initialization",
                    expr.line,
                )
            return
        if isinstance(expr, BinaryOp):
            if expr.op == "/":
                if self._expr_is_const_zero(expr.right):
                    self._add(
                        "error",
                        "E_DIV_ZERO",
                        "division by constant zero",
                        expr.line,
                    )
            self._analyze_expr(expr.left)
            self._analyze_expr(expr.right)
            return
        if isinstance(expr, UnaryOp):
            self._analyze_expr(expr.operand)
            return
        if isinstance(expr, CallExpr):
            for a in expr.args:
                self._analyze_expr(a)
            callee = self._func_map.get(expr.name)
            if callee is None:
                self._add(
                    "error",
                    "E_UNDEF_CALL",
                    f"call to undefined function '{expr.name}'",
                    expr.line,
                )
                return
            exp = len(callee.params)
            got = len(expr.args)
            if exp != got:
                self._add(
                    "error",
                    "E_ARG_MISMATCH",
                    f"function '{expr.name}' expects {exp} argument(s), got {got}",
                    expr.line,
                )
            return

    def _expr_is_const_zero(self, e) -> bool:
        v = self._const_eval(e)
        return v == 0

    def _expr_const_truthy(self, e) -> bool:
        v = self._const_eval(e)
        if v is None:
            return False
        return v != 0

    def _const_eval(self, e) -> Optional[int]:
        if isinstance(e, Literal):
            return e.value
        if isinstance(e, UnaryOp):
            if e.op == "-" and isinstance(e.operand, Literal):
                return -e.operand.value
            if e.op == "+" and isinstance(e.operand, Literal):
                return e.operand.value
            if e.op == "!" and isinstance(e.operand, Literal):
                return 0 if e.operand.value else 1
        if isinstance(e, BinaryOp) and e.op in ("+", "-", "*", "/"):
            a = self._const_eval(e.left)
            b = self._const_eval(e.right)
            if a is None or b is None:
                return None
            if e.op == "+":
                return a + b
            if e.op == "-":
                return a - b
            if e.op == "*":
                return a * b
            if e.op == "/" and b != 0:
                return a // b
        return None

    def _stmt_contains_break(self, stmt: Statement) -> bool:
        if isinstance(stmt, BreakStmt):
            return True
        if isinstance(stmt, Block):
            return any(self._stmt_contains_break(s) for s in stmt.statements)
        if isinstance(stmt, IfStmt):
            a = self._stmt_contains_break(stmt.then_branch)
            b = (
                self._stmt_contains_break(stmt.else_branch)
                if stmt.else_branch
                else False
            )
            return a or b
        if isinstance(stmt, WhileStmt):
            return self._stmt_contains_break(stmt.body)
        return False

    def _stmt_always_returns(self, stmt: Statement) -> bool:
        """True if every execution path through stmt ends with return."""
        if isinstance(stmt, ReturnStmt):
            return True
        if isinstance(stmt, Block):
            for s in stmt.statements:
                if self._stmt_always_returns(s):
                    return True
            return False
        if isinstance(stmt, IfStmt):
            if stmt.else_branch:
                return self._stmt_always_returns(stmt.then_branch) and self._stmt_always_returns(
                    stmt.else_branch
                )
            return False
        if isinstance(stmt, WhileStmt):
            return False
        return False

    def _stmt_line(self, stmt: Statement) -> int:
        if hasattr(stmt, "line"):
            return int(getattr(stmt, "line"))
        return 1


def analyze_program(program: Program) -> AnalysisResult:
    """Convenience wrapper."""
    return StaticAnalyzer(program).analyze()
