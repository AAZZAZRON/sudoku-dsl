from abc import ABC, abstractmethod
from enum import Enum

from src.ast import AST

class CtxKey(Enum):
    NAME = "name"
    ROWS = "rows"
    COLS = "cols"
    BOX_ROW_SIZE = "box_row_size"
    BOX_COL_SIZE = "box_col_size"
    ALLOWED_NUMBERS = "allowed_numbers"

default_key_vals = {
    CtxKey.NAME: "My-Sudoku",
    CtxKey.ROWS: 9,
    CtxKey.COLS: 9,
    CtxKey.BOX_ROW_SIZE: 3,
    CtxKey.BOX_COL_SIZE: 3,
    CtxKey.ALLOWED_NUMBERS: set(range(1, 10))
}

class RequestCtx:
    def __init__(self):
        self.ctx = {}
    
    def get(self, key: CtxKey):
        return self.ctx.get(key, default_key_vals[key])

    def set(self, key: CtxKey, value):
        self.ctx[key] = value

    def has(self, key: CtxKey) -> bool:
        return key in self.ctx

class CompilerPass(ABC):
    @abstractmethod
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        return ast
    