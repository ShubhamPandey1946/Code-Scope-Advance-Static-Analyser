# lexer.py
"""
Lexical analysis: regex-based tokenizer for a simplified C subset.

Tracks line (and column) numbers for error reporting. Skips whitespace and
line comments // ... and block comments /* ... */.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum, auto
from typing import Iterator, List, Optional, Tuple


class TokenKind(Enum):
    """Token kinds produced by the lexer."""

    # Keywords
    INT = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    RETURN = auto()
    BREAK = auto()

    # Identifiers and literals
    IDENT = auto()
    NUMBER = auto()

    # Operators and punctuation (single/multi-char)
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    EQ = auto()
    EQEQ = auto()
    NEQ = auto()
    LT = auto()
    GT = auto()
    LE = auto()
    GE = auto()
    ANDAND = auto()
    OROR = auto()
    BANG = auto()

    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    SEMI = auto()
    COMMA = auto()

    EOF = auto()


KEYWORDS = {
    "int": TokenKind.INT,
    "if": TokenKind.IF,
    "else": TokenKind.ELSE,
    "while": TokenKind.WHILE,
    "return": TokenKind.RETURN,
    "break": TokenKind.BREAK,
}


@dataclass
class Token:
    """A single token with position and optional lexeme."""

    kind: TokenKind
    lexeme: str
    line: int
    col: int


# Order matters: longer patterns first for operators (==, !=, <=, >=, &&, ||)
_TOKEN_SPEC = [
    ("COMMENT_LINE", r"//[^\n]*"),
    ("COMMENT_BLOCK", r"/\*[\s\S]*?\*/"),
    ("WS", r"[ \t\r]+"),
    ("NEWLINE", r"\n"),
    ("NUMBER", r"\d+"),
    ("IDENT", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("EQEQ", r"=="),
    ("NEQ", r"!="),
    ("LE", r"<="),
    ("GE", r">="),
    ("ANDAND", r"&&"),
    ("OROR", r"\|\|"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("STAR", r"\*"),
    ("SLASH", r"/"),
    ("EQ", r"="),
    ("LT", r"<"),
    ("GT", r">"),
    ("BANG", r"!"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("SEMI", r";"),
    ("COMMA", r","),
]

_MASTER_RE = re.compile(
    "|".join(f"(?P<{name}>{pat})" for name, pat in _TOKEN_SPEC), re.MULTILINE
)


def _map_to_token_kind(group: str, text: str) -> Optional[TokenKind]:
    """Map regex group name to TokenKind; IDENT may become keyword."""
    if group == "NUMBER":
        return TokenKind.NUMBER
    if group == "IDENT":
        return KEYWORDS.get(text, TokenKind.IDENT)
    mapping = {
        "PLUS": TokenKind.PLUS,
        "MINUS": TokenKind.MINUS,
        "STAR": TokenKind.STAR,
        "SLASH": TokenKind.SLASH,
        "EQ": TokenKind.EQ,
        "EQEQ": TokenKind.EQEQ,
        "NEQ": TokenKind.NEQ,
        "LT": TokenKind.LT,
        "GT": TokenKind.GT,
        "LE": TokenKind.LE,
        "GE": TokenKind.GE,
        "ANDAND": TokenKind.ANDAND,
        "OROR": TokenKind.OROR,
        "BANG": TokenKind.BANG,
        "LPAREN": TokenKind.LPAREN,
        "RPAREN": TokenKind.RPAREN,
        "LBRACE": TokenKind.LBRACE,
        "RBRACE": TokenKind.RBRACE,
        "SEMI": TokenKind.SEMI,
        "COMMA": TokenKind.COMMA,
    }
    return mapping.get(group)


class LexerError(Exception):
    """Raised when input cannot be tokenized."""

    def __init__(self, message: str, line: int, col: int) -> None:
        super().__init__(f"{message} at line {line}, column {col}")
        self.line = line
        self.col = col


class Lexer:
    """
    Regex-based scanner. Tokenize entire source or iterate.

    Line numbers start at 1. Column is 1-based at token start.
    """

    def __init__(self, source: str) -> None:
        self._source = source
        self._line = 1
        self._col = 1
        self._pos = 0
        self._tokens: List[Token] = []

    def tokenize(self) -> List[Token]:
        """Scan full input and return token list including EOF."""
        self._tokens = []
        self._line = 1
        self._col = 1
        self._pos = 0
        while self._pos < len(self._source):
            self._next_token()
        end_line, end_col = self._line, self._col
        self._tokens.append(Token(TokenKind.EOF, "", end_line, end_col))
        return self._tokens

    def _advance_pos(self, n: int, text: str) -> None:
        """Update line/col after consuming n chars of text."""
        for ch in text[:n]:
            if ch == "\n":
                self._line += 1
                self._col = 1
            else:
                self._col += 1
        self._pos += n

    def _next_token(self) -> None:
        if self._pos >= len(self._source):
            return
        rest = self._source[self._pos :]
        m = _MASTER_RE.match(rest)
        if not m:
            raise LexerError(f"Invalid character {rest[0]!r}", self._line, self._col)

        group = m.lastgroup
        assert group is not None
        text = m.group(group)
        start_line, start_col = self._line, self._col

        if group in ("WS",):
            self._advance_pos(len(text), text)
            return
        if group == "NEWLINE":
            self._advance_pos(len(text), text)
            return
        if group == "COMMENT_LINE":
            self._advance_pos(len(text), text)
            return
        if group == "COMMENT_BLOCK":
            self._advance_pos(len(text), text)
            return

        kind = _map_to_token_kind(group, text)
        if kind is None:
            raise LexerError(f"Unknown token group {group}", start_line, start_col)

        self._advance_pos(len(text), text)
        self._tokens.append(Token(kind, text, start_line, start_col))


def tokenize(source: str) -> List[Token]:
    """Convenience: return tokens for source string."""
    return Lexer(source).tokenize()
