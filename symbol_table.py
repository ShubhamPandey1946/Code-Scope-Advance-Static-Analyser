# symbol_table.py
"""
Stack-based symbol table for nested scopes (functions, blocks).

Each scope is a mapping from name to Symbol. Entering a block pushes a scope;
leaving pops. Supports lookup from inner to outer and redeclaration detection
within the same scope.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Dict, List, Optional


class SymbolKind(Enum):
    """Kind of symbol in the simplified language (only int for variables)."""

    INT = auto()
    PARAM = auto()
    FUNCTION = auto()


@dataclass
class Symbol:
    """
    One symbol entry: name, type/kind, initialization and usage flags,
    declaration line, and scope nesting depth (0 = outermost in current function).
    """

    name: str
    kind: SymbolKind
    initialized: bool = False
    used: bool = False
    decl_line: int = 0
    scope_level: int = 0

    def __repr__(self) -> str:
        return (
            f"Symbol({self.name!r}, {self.kind.name}, init={self.initialized}, "
            f"used={self.used}, line={self.decl_line}, scope={self.scope_level})"
        )


class SymbolTable:
    """
    Stack of scopes: each scope maps identifier -> Symbol.
    """

    def __init__(self) -> None:
        self._scopes: List[Dict[str, Symbol]] = [{}]
        self._scope_level: int = 0

    def push_scope(self) -> None:
        """Enter a new block scope."""
        self._scopes.append({})
        self._scope_level += 1

    def pop_scope(self) -> None:
        """Leave the innermost block scope."""
        if len(self._scopes) <= 1:
            raise RuntimeError("cannot pop global/function scope incorrectly")
        self._scopes.pop()
        self._scope_level -= 1

    @property
    def current_level(self) -> int:
        """Current nesting depth (number of scopes - 1 after function entry)."""
        return self._scope_level

    def declare(
        self,
        name: str,
        kind: SymbolKind,
        decl_line: int,
        initialized: bool = False,
    ) -> Symbol:
        """
        Declare a name in the current (innermost) scope.
        Raises ValueError if already declared in this scope.
        """
        cur = self._scopes[-1]
        if name in cur:
            raise ValueError(f"redeclaration of {name!r}")
        sym = Symbol(
            name=name,
            kind=kind,
            initialized=initialized,
            used=False,
            decl_line=decl_line,
            scope_level=self._scope_level,
        )
        cur[name] = sym
        return sym

    def lookup(self, name: str) -> Optional[Symbol]:
        """Resolve name in inner-to-outer order."""
        for scope in reversed(self._scopes):
            if name in scope:
                return scope[name]
        return None

    def lookup_current_scope_only(self, name: str) -> Optional[Symbol]:
        """Resolve name in the innermost scope only (for redeclaration checks)."""
        return self._scopes[-1].get(name)

    def lookup_outer_scopes(self, name: str) -> Optional[Symbol]:
        """Resolve name in any scope except the innermost (shadowing detection)."""
        if len(self._scopes) < 2:
            return None
        for scope in reversed(self._scopes[:-1]):
            if name in scope:
                return scope[name]
        return None

    def symbols_in_current_scope(self) -> Dict[str, Symbol]:
        """Copy of the innermost scope mapping (for unused-variable checks)."""
        return dict(self._scopes[-1])
