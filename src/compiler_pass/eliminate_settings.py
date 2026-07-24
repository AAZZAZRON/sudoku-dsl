# Reads all of the settings statements in the AST and stores in RequestCtx. This pass runs first. 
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
    
    def handleAllowedNumbersStmt(self, stmt: AllowedNumbersStmt):
        self.ctx.set(CtxKey.ALLOWED_NUMBERS, set(stmt.numbers))
        return None
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
