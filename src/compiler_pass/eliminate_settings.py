# Reads all of the settings statements in the AST and stores in RequestCtx. This pass runs first. 
# Check that box size is compatible with row/col size.
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateSettingsPass(CompilerPass, ASTVisitor):
    def handleNameStmt(self, stmt: NameStmt):
        self.ctx.set(CtxKey.NAME, stmt.name)
        return None
    
    def handleGridSizeStmt(self, stmt: GridSizeStmt):
        self.ctx.set(CtxKey.ROWS, stmt.row_size)
        self.ctx.set(CtxKey.COLS, stmt.col_size)
        return None

    def handleBoxSizeStmt(self, stmt: BoxSizeStmt):
        self.ctx.set(CtxKey.BOX_ROW_SIZE, stmt.box_row_size)
        self.ctx.set(CtxKey.BOX_COL_SIZE, stmt.box_col_size)
        return None

    def handleAllowedNumbersStmt(self, stmt: AllowedNumbersStmt):
        self.ctx.set(CtxKey.ALLOWED_NUMBERS, set(stmt.numbers))
        return None
    
    def checkBoxSize(self):
        if self.ctx.get(CtxKey.ROWS) % self.ctx.get(CtxKey.BOX_ROW_SIZE) != 0:
            raise Exception(f"Row size {self.ctx.get(CtxKey.ROWS)} is not divisible by box row size {self.ctx.get(CtxKey.BOX_ROW_SIZE)}")
        if self.ctx.get(CtxKey.COLS) % self.ctx.get(CtxKey.BOX_COL_SIZE) != 0:
            raise Exception(f"Column size {self.ctx.get(CtxKey.COLS)} is not divisible by box column size {self.ctx.get(CtxKey.BOX_COL_SIZE)}")
        pass
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        ret = self.traverseAst(ast)
        self.checkBoxSize()
        return ret
