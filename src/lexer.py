from src.diagnostics import CompileError
from src.source import FileLoc
from src.tokens import CELL_PATTERN, Token, TokenKind

class FileReader:
    def __init__(self, file_name):
        with open(file_name, "r") as f:
            self.text = f.read()
        self.pos = 0
        self.line = 1
        self.col = 1
    
    def loc(self):
        return FileLoc(self.line, self.col, self.pos)
    
    def peek(self):
        if self.pos >= len(self.text):
            return ""
        return self.text[self.pos]
    
    def next(self):
        if self.pos >= len(self.text):
            return ""
        c = self.text[self.pos]
        self.pos += 1
        if c == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return c

    def skip_ws(self):
        while self.peek().isspace():
            self.next()


class Lexer:
    def __init__(self, source):
        self.file = FileReader(source)
    
    def scan_integer(self):
        num = 0
        while self.file.peek().isnumeric():
            num = num * 10 + int(self.file.next())
        return TokenKind.INTEGER, str(num)
    
    def scan_identifier_or_keyword(self):
        s = ""
        while self.file.peek().isalnum():
            s += self.file.next()
        match s:
            case "region": kind = TokenKind.REGION
            case "given": kind = TokenKind.GIVEN
            case s if CELL_PATTERN.match(s): kind = TokenKind.CELL
            case _: kind = TokenKind.IDENTIFIER
        return kind, s
    
    def scan(self):
        c = self.file.peek()
        match c:
            case "": return TokenKind.EOF, ""
            case "[": return TokenKind.LBRACKET, self.file.next()
            case "]": return TokenKind.RBRACKET, self.file.next()
            case "(": return TokenKind.LPAREN, self.file.next()
            case ")": return TokenKind.RPAREN, self.file.next()
            case "{": return TokenKind.LBRACE, self.file.next()
            case "}": return TokenKind.RBRACE, self.file.next()
            case ",": return TokenKind.COMMA, self.file.next()
            case ";": return TokenKind.SEMICOLON, self.file.next()
            case "=": return TokenKind.EQUALS, self.file.next()
            case c if c.isnumeric(): return self.scan_integer()
            case _: return self.scan_identifier_or_keyword()
    
    def next_token(self):
        self.file.skip_ws()
        start = self.file.loc()
        kind, lexeme = self.scan()
        end = self.file.loc()
        if kind != TokenKind.EOF and end.offset == start.offset:
            raise CompileError(
                (start, FileLoc(start.line, start.col + 1, start.offset + 1)),
                f"unexpected character {self.file.peek()!r}",
            )
        return Token(kind, lexeme, (start, end))
    
    def lex(self) -> list[Token]:
        tokens = []
        while True:
            token = self.next_token()
            tokens.append(token)
            if token.kind == TokenKind.EOF:
                break
        return tokens
