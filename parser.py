# parser.py
"""
Recursive-descent parser for the simplified C subset.

Entry points mirror the grammar: parse_program(), parse_function(), parse_block(),
parse_statement(), parse_expression(). Builds an AST (see ast_nodes).
"""

from __future__ import annotations

from typing import List, Optional

from ast_nodes import (
    Assign,
    BinaryOp,
    Block,
    BreakStmt,
    CallExpr,
    Expr,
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
from lexer import Token, TokenKind


class ParseError(Exception):
    """Syntax error with location."""

    def __init__(self, message: str, line: int, col: int) -> None:
        super().__init__(f"{message} at line {line}, column {col}")
        self.line = line
        self.col = col


class Parser:
    """Top-down parser over a token stream."""

    def __init__(self, tokens: List[Token]) -> None:
        self._tokens = tokens
        self._i = 0

    def _peek(self) -> Token:
        if self._i >= len(self._tokens):
            return self._tokens[-1]
        return self._tokens[self._i]

    def _advance(self) -> Token:
        t = self._peek()
        if self._i < len(self._tokens):
            self._i += 1
        return t

    def _expect(self, kind: TokenKind, msg: str) -> Token:
        t = self._peek()
        if t.kind != kind:
            raise ParseError(msg, t.line, t.col)
        return self._advance()

    def parse_program(self) -> Program:
        """program: function*"""
        funcs: List[FunctionDef] = []
        while self._peek().kind != TokenKind.EOF:
            funcs.append(self.parse_function())
        return Program(functions=funcs)

    def parse_function(self) -> FunctionDef:
        """function: INT IDENT '(' parameters? ')' block"""
        t0 = self._expect(TokenKind.INT, "expected 'int'")
        name_tok = self._expect(TokenKind.IDENT, "expected function name")
        self._expect(TokenKind.LPAREN, "expected '('")
        params: List[str] = []
        if self._peek().kind == TokenKind.INT:
            self._advance()
            p = self._expect(TokenKind.IDENT, "expected parameter name")
            params.append(p.lexeme)
            while self._peek().kind == TokenKind.COMMA:
                self._advance()
                self._expect(TokenKind.INT, "expected 'int'")
                p2 = self._expect(TokenKind.IDENT, "expected parameter name")
                params.append(p2.lexeme)
        self._expect(TokenKind.RPAREN, "expected ')'")
        body = self.parse_block()
        fd = FunctionDef(name=name_tok.lexeme, params=params, body=body, line=t0.line)
        return fd

    def parse_block(self) -> Block:
        """block: '{' statement* '}'"""
        lb = self._expect(TokenKind.LBRACE, "expected '{'")
        stmts: List[Statement] = []
        while self._peek().kind != TokenKind.RBRACE:
            if self._peek().kind == TokenKind.EOF:
                raise ParseError("unclosed block", lb.line, lb.col)
            stmts.append(self.parse_statement())
        self._expect(TokenKind.RBRACE, "expected '}'")
        return Block(statements=stmts, line=lb.line)

    def parse_statement(self) -> Statement:
        """statement: decl | if | while | return | break | block | assign | expr_stmt"""
        t = self._peek()
        if t.kind == TokenKind.INT:
            return self._parse_declaration()
        if t.kind == TokenKind.IF:
            return self._parse_if()
        if t.kind == TokenKind.WHILE:
            return self._parse_while()
        if t.kind == TokenKind.RETURN:
            return self._parse_return()
        if t.kind == TokenKind.BREAK:
            return self._parse_break()
        if t.kind == TokenKind.LBRACE:
            inner = self.parse_block()
            # Block is a Statement in our AST
            return inner
        if t.kind == TokenKind.IDENT:
            # assign, call, or expr starting with id
            la = self._tokens[self._i + 1] if self._i + 1 < len(self._tokens) else t
            if la.kind == TokenKind.EQ:
                return self._parse_assignment()
            if la.kind == TokenKind.LPAREN:
                ex = self.parse_expression()
                self._expect(TokenKind.SEMI, "expected ';' after expression")
                return ExprStmt(expr=ex, line=t.line)
            # Could be identifier used as expr: x;
            ex2 = self.parse_expression()
            self._expect(TokenKind.SEMI, "expected ';'")
            return ExprStmt(expr=ex2, line=t.line)
        # expression statement starting with (, number, unary, etc.
        ex = self.parse_expression()
        self._expect(TokenKind.SEMI, "expected ';'")
        return ExprStmt(expr=ex, line=t.line)

    def _parse_declaration(self) -> VarDecl:
        line = self._advance().line  # INT
        id_tok = self._expect(TokenKind.IDENT, "expected variable name")
        init: Optional[Expr] = None
        if self._peek().kind == TokenKind.EQ:
            self._advance()
            init = self.parse_expression()
        self._expect(TokenKind.SEMI, "expected ';' after declaration")
        return VarDecl(name=id_tok.lexeme, init=init, line=line)

    def _parse_assignment(self) -> Assign:
        id_tok = self._expect(TokenKind.IDENT, "expected identifier")
        self._expect(TokenKind.EQ, "expected '='")
        val = self.parse_expression()
        self._expect(TokenKind.SEMI, "expected ';' after assignment")
        return Assign(name=id_tok.lexeme, value=val, line=id_tok.line)

    def _parse_if(self) -> IfStmt:
        line = self._advance().line  # IF
        self._expect(TokenKind.LPAREN, "expected '('")
        cond = self.parse_expression()
        self._expect(TokenKind.RPAREN, "expected ')'")
        then_s = self.parse_statement()
        else_s: Optional[Statement] = None
        if self._peek().kind == TokenKind.ELSE:
            self._advance()
            else_s = self.parse_statement()
        return IfStmt(
            condition=cond, then_branch=then_s, else_branch=else_s, line=line
        )

    def _parse_while(self) -> WhileStmt:
        line = self._advance().line
        self._expect(TokenKind.LPAREN, "expected '('")
        cond = self.parse_expression()
        self._expect(TokenKind.RPAREN, "expected ')'")
        body = self.parse_statement()
        return WhileStmt(condition=cond, body=body, line=line)

    def _parse_return(self) -> ReturnStmt:
        line = self._advance().line
        val: Optional[Expr] = None
        if self._peek().kind != TokenKind.SEMI:
            val = self.parse_expression()
        self._expect(TokenKind.SEMI, "expected ';' after return")
        return ReturnStmt(value=val, line=line)

    def _parse_break(self) -> BreakStmt:
        line = self._advance().line
        self._expect(TokenKind.SEMI, "expected ';' after break")
        return BreakStmt(line=line)

    # ---- Expressions (precedence climbing) ----

    def parse_expression(self) -> Expr:
        """Parse assignment is not in grammar (only stmt level); parse logical or."""
        return self._parse_logical_or()

    def _parse_logical_or(self) -> Expr:
        left = self._parse_logical_and()
        while self._peek().kind == TokenKind.OROR:
            op = self._advance().lexeme
            right = self._parse_logical_and()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_logical_and(self) -> Expr:
        left = self._parse_equality()
        while self._peek().kind == TokenKind.ANDAND:
            op = self._advance().lexeme
            right = self._parse_equality()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_equality(self) -> Expr:
        left = self._parse_relational()
        while self._peek().kind in (TokenKind.EQEQ, TokenKind.NEQ):
            op = self._advance().lexeme
            right = self._parse_relational()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_relational(self) -> Expr:
        left = self._parse_additive()
        while self._peek().kind in (
            TokenKind.LT,
            TokenKind.GT,
            TokenKind.LE,
            TokenKind.GE,
        ):
            op = self._advance().lexeme
            right = self._parse_additive()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_additive(self) -> Expr:
        left = self._parse_multiplicative()
        while self._peek().kind in (TokenKind.PLUS, TokenKind.MINUS):
            op = self._advance().lexeme
            right = self._parse_multiplicative()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_multiplicative(self) -> Expr:
        left = self._parse_unary()
        while self._peek().kind in (TokenKind.STAR, TokenKind.SLASH):
            op = self._advance().lexeme
            right = self._parse_unary()
            line = left.line if hasattr(left, "line") else self._peek().line
            left = BinaryOp(op=op, left=left, right=right, line=line)
        return left

    def _parse_unary(self) -> Expr:
        if self._peek().kind == TokenKind.MINUS:
            line = self._advance().line
            return UnaryOp(op="-", operand=self._parse_unary(), line=line)
        if self._peek().kind == TokenKind.PLUS:
            line = self._advance().line
            return UnaryOp(op="+", operand=self._parse_unary(), line=line)
        if self._peek().kind == TokenKind.BANG:
            line = self._advance().line
            return UnaryOp(op="!", operand=self._parse_unary(), line=line)
        return self._parse_primary()

    def _parse_primary(self) -> Expr:
        t = self._peek()
        if t.kind == TokenKind.NUMBER:
            self._advance()
            return Literal(value=int(t.lexeme), line=t.line)
        if t.kind == TokenKind.IDENT:
            self._advance()
            if self._peek().kind == TokenKind.LPAREN:
                self._advance()
                args: List[Expr] = []
                if self._peek().kind != TokenKind.RPAREN:
                    args.append(self.parse_expression())
                    while self._peek().kind == TokenKind.COMMA:
                        self._advance()
                        args.append(self.parse_expression())
                self._expect(TokenKind.RPAREN, "expected ')' after arguments")
                return CallExpr(name=t.lexeme, args=args, line=t.line)
            return Identifier(name=t.lexeme, line=t.line)
        if t.kind == TokenKind.LPAREN:
            self._advance()
            e = self.parse_expression()
            self._expect(TokenKind.RPAREN, "expected ')'")
            return e
        raise ParseError("expected expression", t.line, t.col)


def parse_program(tokens: List[Token]) -> Program:
    """Parse token list into a Program AST."""
    p = Parser(tokens)
    return p.parse_program()
