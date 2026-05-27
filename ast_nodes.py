# ast_nodes.py
"""
Abstract Syntax Tree node definitions for the simplified C subset.

Each node subclasses ASTNode and carries optional line/column for diagnostics.
Visitors (analyzer, pretty-printer) dispatch on node types via isinstance checks.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, List, Optional


class ASTNode(ABC):
    """Base class for all AST nodes."""

    line: int = 0
    col: int = 0

    @abstractmethod
    def children(self) -> List["ASTNode"]:
        """Return child nodes for tree walks."""
        ...


@dataclass
class Program(ASTNode):
    """Root: sequence of top-level function definitions."""

    functions: List["FunctionDef"] = field(default_factory=list)

    def children(self) -> List[ASTNode]:
        return list(self.functions)


@dataclass
class FunctionDef(ASTNode):
    """Function: int name(params) { body }"""

    name: str = ""
    params: List[str] = field(default_factory=list)
    body: "Block" = field(default_factory=lambda: Block())
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.body]


class Statement(ASTNode, ABC):
    """Base for all statements."""

    pass


@dataclass
class Block(Statement):
    """Compound statement: { stmts }"""

    statements: List["Statement"] = field(default_factory=list)
    line: int = 0

    def children(self) -> List[ASTNode]:
        return list(self.statements)


@dataclass
class VarDecl(Statement):
    """int x; or int x = expr;"""

    name: str = ""
    init: Optional["Expr"] = None
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.init] if self.init else []


@dataclass
class Assign(Statement):
    """x = expr;"""

    name: str = ""
    value: "Expr" = field(default_factory=lambda: Literal(0))
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.value]


@dataclass
class ExprStmt(Statement):
    """expr; (e.g. call or side-effect expression)"""

    expr: "Expr" = field(default_factory=lambda: Literal(0))
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.expr]


@dataclass
class IfStmt(Statement):
    """if (cond) then_ (else else_)"""

    condition: "Expr" = field(default_factory=lambda: Literal(1))
    then_branch: "Statement" = field(default_factory=lambda: Block())
    else_branch: Optional["Statement"] = None
    line: int = 0

    def children(self) -> List[ASTNode]:
        ch: List[ASTNode] = [self.condition, self.then_branch]
        if self.else_branch:
            ch.append(self.else_branch)
        return ch


@dataclass
class WhileStmt(Statement):
    """while (cond) body"""

    condition: "Expr" = field(default_factory=lambda: Literal(1))
    body: "Statement" = field(default_factory=lambda: Block())
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.condition, self.body]


@dataclass
class ReturnStmt(Statement):
    """return expr; or return;"""

    value: Optional["Expr"] = None
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.value] if self.value else []


@dataclass
class BreakStmt(Statement):
    """break;"""

    line: int = 0

    def children(self) -> List[ASTNode]:
        return []


class Expr(ASTNode, ABC):
    """Base for expressions."""

    pass


@dataclass
class BinaryOp(Expr):
    """Binary operator application."""

    op: str = ""
    left: "Expr" = field(default_factory=lambda: Literal(0))
    right: "Expr" = field(default_factory=lambda: Literal(0))
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.left, self.right]


@dataclass
class UnaryOp(Expr):
    """Unary -, +, !"""

    op: str = ""
    operand: "Expr" = field(default_factory=lambda: Literal(0))
    line: int = 0

    def children(self) -> List[ASTNode]:
        return [self.operand]


@dataclass
class Literal(Expr):
    """Integer literal."""

    value: int = 0
    line: int = 0

    def children(self) -> List[ASTNode]:
        return []


@dataclass
class Identifier(Expr):
    """Variable reference."""

    name: str = ""
    line: int = 0

    def children(self) -> List[ASTNode]:
        return []


@dataclass
class CallExpr(Expr):
    """function call: name(args)"""

    name: str = ""
    args: List["Expr"] = field(default_factory=list)
    line: int = 0

    def children(self) -> List[ASTNode]:
        return list(self.args)
