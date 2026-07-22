import os
import tempfile

from src.lexer import Lexer
from src.parser import Parser
from src.pass_manager import PassManager
from src.ast import AST
from src.tokens import Token
from src.compiler_pass import RequestCtx


class DSLTestCase:
    """Base class with helpers for exercising the lexer/parser/pass pipeline from
    in-memory source strings instead of files on disk. A fresh RequestCtx is
    created before each test method as self.ctx."""

    def setup_method(self):
        self.ctx = RequestCtx()

    def lex_source(self, source: str) -> list[Token]:
        fd, path = tempfile.mkstemp(suffix=".ir")
        try:
            with os.fdopen(fd, "w") as f:
                f.write(source)
            return Lexer(path).lex()
        finally:
            os.remove(path)

    def parse_source(self, source: str) -> AST:
        return Parser(self.lex_source(source)).parse()

    def run_passes(self, ast: AST) -> AST:
        return PassManager().run(ast)

    def parse_and_run_passes(self, source: str) -> AST:
        return self.run_passes(self.parse_source(source))
