from src.tokens import Token, TokenKind
import re

class FileReader:
    def __init__(self, file_name):
        with open(file_name, "r") as f:
            self.text = f.read()
        self.pos = 0
    
    def peek(self):
        if self.pos >= len(self.text):
            return ""
        return self.text[self.pos]
    
    def next(self):
        if self.pos >= len(self.text):
            return ""
        c = self.text[self.pos]
        self.pos += 1
        return c

    def skip_ws(self):
        while self.peek().isspace():
            self.next()


class Lexer:
    def __init__(self, source):
        self.file = FileReader(source)
    
    def lex_integer(self):
        num = 0
        while self.file.peek().isnumeric():
            num = num * 10 + int(self.file.next())
        return Token(TokenKind.INTEGER, num)
    
    def lex_identifier_or_keyword(self):
        s = ""
        while self.file.peek().isalnum():
            s += self.file.next()
        match s:
            case "name": kind = TokenKind.NAME
            case "grid": kind = TokenKind.GRID
            case "boxsize": kind = TokenKind.BOXSIZE
            case "region": kind = TokenKind.REGION
            case "cells": kind = TokenKind.CELLS
            case "diagonal": kind = TokenKind.DIAGONAL
            case "numbers": kind = TokenKind.NUMBERS
            case "unique": kind = TokenKind.UNIQUE
            case "by": kind = TokenKind.BY
            case "to": kind = TokenKind.TO
            
            case "rows": kind = TokenKind.ROWS
            case "row": kind = TokenKind.ROW
            case "columns": kind = TokenKind.COLUMNS
            case "column": kind = TokenKind.COLUMN
            case "boxes": kind = TokenKind.BOXES
            case "box": kind = TokenKind.BOX
            case s if re.search(r"^r\d+c\d+$", s): kind = TokenKind.CELL
            case _: kind = TokenKind.IDENTIFIER
        return Token(kind, s)
        
    
    def next_token(self):
        self.file.skip_ws()
        c = self.file.peek()
        match c:
            case "": return Token(TokenKind.EOF, "")
            case "{": return Token(TokenKind.LBRACKET, self.file.next())
            case "}": return Token(TokenKind.RBRACKET, self.file.next())
            case ",": return Token(TokenKind.COMMA, self.file.next())
            case ";": return Token(TokenKind.SEMICOLON, self.file.next())
            case c if c.isnumeric(): return self.lex_integer()
            case _: return self.lex_identifier_or_keyword()
    
    def lex(self) -> list[Token]:
        tokens = []
        while True:
            token = self.next_token()
            tokens.append(token)
            if token.kind == TokenKind.EOF:
                break
        return tokens
