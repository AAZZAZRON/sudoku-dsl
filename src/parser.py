from src.ast import *
from src.diagnostics import CompileError
from src.source import merge
from src.tokens import CELL_PATTERN, Token, TokenKind, describe

class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def peek_token(self):
        return self.tokens[self.pos]
    
    def next_token(self):
        nex = self.tokens[self.pos]
        self.pos += 1
        return nex
    
    def next_token_is(self, kind: TokenKind, where: str = ""):
        """Consume the next token, which must be `kind`.

        `where` is an optional phrase that continues "expected a comma ...",
        so it should read as a continuation: "between cells", "after '='".
        """
        nex = self.next_token()
        if nex.kind != kind:
            expected = describe(kind) + (f" {where}" if where else "")
            raise CompileError(nex.loc, f"expected {expected}, found {describe(nex.kind)}")
        return nex
    
    def parse_symbol(self) -> Symbol:
        tok = self.next_token_is(TokenKind.IDENTIFIER)
        return Symbol(tok.lexeme, loc=tok.loc)
    
    def parse_cell(self) -> Cell:
        tok = self.next_token_is(TokenKind.CELL)
        reg = CELL_PATTERN.match(tok.lexeme)
        if reg is None:
            raise CompileError(tok.loc, f"malformed cell {tok.lexeme!r}")
        return Cell(int(reg.group(1)), int(reg.group(2)), loc=tok.loc)
    
    def parse_given(self) -> Given:
        start = self.next_token_is(TokenKind.GIVEN)
        cell = self.parse_cell()
        self.next_token_is(TokenKind.EQUALS, "after the cell")
        value = self.next_token_is(TokenKind.INTEGER, "after '='")
        end = self.next_token_is(TokenKind.SEMICOLON, "to end the statement")
        return Given(cell, int(value.lexeme), loc=merge(start, end))

    def parse_region(self) -> Region:
        start = self.next_token_is(TokenKind.REGION)
        name = None
        if self.peek_token().kind == TokenKind.IDENTIFIER:
            name = self.parse_symbol()
        self.next_token_is(TokenKind.LBRACE, "to open the region")
        cells = []
        while self.peek_token().kind != TokenKind.RBRACE:
            if cells:
                self.next_token_is(TokenKind.COMMA, "between cells")
            cells.append(self.parse_cell())
        end = self.next_token_is(TokenKind.RBRACE, "to close the region")
        return Region(cells, name=name, loc=merge(start, end))

    def parse_ast(self) -> AST:
        stmts = []
        while self.peek_token().kind != TokenKind.EOF:
            if self.peek_token().kind == TokenKind.GIVEN:
                stmts.append(self.parse_given())
            else:
                stmts.append(self.parse_stmt())
        # An empty file still gets a span: the zero-width one at EOF.
        return AST(stmts, loc=merge(*stmts) if stmts else self.peek_token().loc)

    def parse_stmt(self) -> Stmt:
        identifiers = []
        while self.peek_token().kind == TokenKind.IDENTIFIER:
            identifiers.append(self.parse_symbol())
        if not identifiers:
            raise CompileError(
                self.peek_token().loc,
                f"expected a statement, found {describe(self.peek_token().kind)}",
            )
        area = None
        if self.peek_token().kind == TokenKind.REGION:
            area = self.parse_region()
        elif len(identifiers) == 1:
            raise CompileError(
                identifiers[0].loc, "expected a region or a name after this identifier"
            )
        else:
            area = identifiers.pop()
        end = self.next_token_is(TokenKind.SEMICOLON, "to end the statement")
        return Stmt(identifiers, area, loc=merge(*identifiers, end))
