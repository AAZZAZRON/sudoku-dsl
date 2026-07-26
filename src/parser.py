from src.ast import *
from src.tokens import Token, TokenKind
import re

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
    
    def next_token_is(self, kind: TokenKind, attr: str):
        nex = self.next_token()
        if nex.kind != kind:
            raise Exception(f"Expected token of kind {kind} for {attr}, got {nex.kind}")
        return nex
    
    def parse_expandable_area(self):
        nex = self.peek_token()
        match nex.kind:
            case TokenKind.ROWS:
                self.next_token()
                return Rows()
            case TokenKind.COLUMNS:
                self.next_token()
                return Columns()
            case TokenKind.BOXES:
                self.next_token()
                return Boxes()
            case _: raise Exception(f"Expected expandable area token, got {nex.kind}")
    
    def parse_non_expandable_area(self):
        nex = self.peek_token()
        match nex.kind:
            case TokenKind.CELL:
                self.next_token()
                reg = re.search(r"^r(\d+)c(\d+)$", nex.lexeme)
                row = int(reg.group(1))
                col = int(reg.group(2))
                return Cell(row, col)
            case TokenKind.ROW:
                self.next_token()
                row = self.next_token_is(TokenKind.INTEGER, "row number").lexeme
                return Row(row)
            case TokenKind.COLUMN:
                self.next_token()
                col = self.next_token_is(TokenKind.INTEGER, "column number").lexeme
                return Column(col)
            case TokenKind.BOX:
                self.next_token()
                num = self.next_token_is(TokenKind.INTEGER, "box number").lexeme
                return Box(num)
            case TokenKind.REGION | TokenKind.CELLS:
                self.next_token()
                typ = "region" if nex.kind == TokenKind.REGION else "cells"
                self.next_token_is(TokenKind.LBRACKET, f"{typ} opening {{")
                coverage = []
                while self.peek_token().kind != TokenKind.RBRACKET:
                    coverage.append(self.parse_non_expandable_area())
                    if self.peek_token().kind == TokenKind.COMMA:
                        self.next_token()
                self.next_token_is(TokenKind.RBRACKET, f"{typ} closing }}")
                return Region(coverage) if nex.kind == TokenKind.REGION else Cells(coverage)
            case TokenKind.DIAGONAL:
                self.next_token()
                self.next_token_is(TokenKind.LBRACKET, "diagonal opening {")
                start = self.parse_non_expandable_area()
                self.next_token_is(TokenKind.COMMA, "diagonal comma")
                end = self.parse_non_expandable_area()
                self.next_token_is(TokenKind.RBRACKET, "diagonal closing }")
                return Diagonal(start, end)
            case _: raise Exception(f"Expected non-expandable area token, got {nex.kind}")
    
    def parse_area(self):
        try:
            return self.parse_expandable_area()
        except Exception:
            pass
        try:
            return self.parse_non_expandable_area()
        except Exception:
            raise Exception("Failed to parse area")

    def parse_numbers_stmt(self):
        self.next_token_is(TokenKind.NUMBERS, "numbers")
        self.next_token_is(TokenKind.LBRACKET, "numbers opening {")
        numbers = []
        while self.peek_token().kind != TokenKind.RBRACKET:
            numbers.append(self.next_token_is(TokenKind.INTEGER, "numbers integer").lexeme)
            if self.peek_token().kind == TokenKind.COMMA:
                self.next_token()
        self.next_token_is(TokenKind.RBRACKET, "numbers closing }")
        self.next_token_is(TokenKind.SEMICOLON, "numbers statement semicolon")
        return AllowedNumbersStmt(numbers)
    
    def parse_stmt(self):
        match self.peek_token().kind:
            case TokenKind.NAME:
                self.next_token()
                name = self.next_token_is(TokenKind.IDENTIFIER, "name").lexeme
                self.next_token_is(TokenKind.SEMICOLON, "name statement semicolon")
                return NameStmt(name)
            case TokenKind.GRID:
                self.next_token()
                row_size = self.next_token_is(TokenKind.INTEGER, "grid row size").lexeme
                self.next_token_is(TokenKind.BY, "grid by")
                col_size = self.next_token_is(TokenKind.INTEGER, "grid col size").lexeme
                self.next_token_is(TokenKind.SEMICOLON, "grid statement semicolon")
                return GridSizeStmt(row_size, col_size)
            case TokenKind.BOXSIZE:
                self.next_token()
                box_row_size = self.next_token_is(TokenKind.INTEGER, "boxsize row size").lexeme
                self.next_token_is(TokenKind.BY, "boxsize by")
                box_col_size = self.next_token_is(TokenKind.INTEGER, "boxsize col size").lexeme
                self.next_token_is(TokenKind.SEMICOLON, "boxsize statement semicolon")
                return BoxSizeStmt(box_row_size, box_col_size)
            case TokenKind.NUMBERS:
                return self.parse_numbers_stmt()
            case TokenKind.UNIQUE:
                self.next_token()
                area = self.parse_area()
                self.next_token_is(TokenKind.SEMICOLON, "uniqueness statement semicolon")
                return UniquenessStmt(area)
            case _: raise Exception(f"Expected statement token, got {self.peek_token().kind}")
    
    
    def parse(self) -> AST:
        stmts = []
        while self.peek_token().kind != TokenKind.EOF:
            stmts.append(self.parse_stmt())
        return AST(stmts)
