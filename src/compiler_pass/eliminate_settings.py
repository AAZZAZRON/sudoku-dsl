# Reads all of the settings statements in the AST and stores in RequestCtx. This pass runs first. 
# Check that box size is compatible with row/col size.
import warnings

from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.compiler_pass.exceptions import CompilerPassException, CompilerPassWarning
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateSettingsPass(CompilerPass, ASTVisitor):
    def handleNameStmt(self, stmt: NameStmt):
        if self.ctx.has(CtxKey.NAME):
            warnings.warn(CompilerPassWarning(type(self).__name__, "Name is already set, overwriting"))
        self.ctx.set(CtxKey.NAME, stmt.name)
        return None

    def handleGridSizeStmt(self, stmt: GridSizeStmt):
        if self.ctx.has(CtxKey.ROWS) or self.ctx.has(CtxKey.COLS):
            warnings.warn(CompilerPassWarning(type(self).__name__, "Grid size is already set, overwriting"))
        if stmt.row_size <= 0 or stmt.col_size <= 0:
            raise CompilerPassException(type(self).__name__, f"Grid size must be positive, got rows={stmt.row_size}, cols={stmt.col_size}")
        self.ctx.set(CtxKey.ROWS, stmt.row_size)
        self.ctx.set(CtxKey.COLS, stmt.col_size)
        return None

    def handleBoxSizeStmt(self, stmt: BoxSizeStmt):
        if self.ctx.has(CtxKey.BOX_ROW_SIZE) or self.ctx.has(CtxKey.BOX_COL_SIZE):
            warnings.warn(CompilerPassWarning(type(self).__name__, "Box size is already set, overwriting"))
        if stmt.box_row_size <= 0 or stmt.box_col_size <= 0:
            raise CompilerPassException(type(self).__name__, f"Box size must be positive, got rows={stmt.box_row_size}, cols={stmt.box_col_size}")
        self.ctx.set(CtxKey.BOX_ROW_SIZE, stmt.box_row_size)
        self.ctx.set(CtxKey.BOX_COL_SIZE, stmt.box_col_size)
        return None

    def handleAllowedNumbersStmt(self, stmt: AllowedNumbersStmt):
        if self.ctx.has(CtxKey.ALLOWED_NUMBERS):
            warnings.warn(CompilerPassWarning(type(self).__name__, "Allowed numbers is already set, overwriting"))
        self.ctx.set(CtxKey.ALLOWED_NUMBERS, set(stmt.numbers))
        return None
    
    def checkBoxSize(self):
        if self.ctx.get(CtxKey.ROWS) % self.ctx.get(CtxKey.BOX_ROW_SIZE) != 0:
            raise CompilerPassException(type(self).__name__, f"Row size {self.ctx.get(CtxKey.ROWS)} is not divisible by box row size {self.ctx.get(CtxKey.BOX_ROW_SIZE)}")
        if self.ctx.get(CtxKey.COLS) % self.ctx.get(CtxKey.BOX_COL_SIZE) != 0:
            raise CompilerPassException(type(self).__name__, f"Column size {self.ctx.get(CtxKey.COLS)} is not divisible by box column size {self.ctx.get(CtxKey.BOX_COL_SIZE)}")
        pass
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        ret = self.traverseAst(ast)
        self.checkBoxSize()
        return ret
