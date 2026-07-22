# Reads all of the settings statements in the AST and stores in RequestCtx. This pass runs first. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.ast import *

class EliminateSettingsPass(CompilerPass):
    def run(self, ast: AST, ctx: RequestCtx) -> None:
        stmts = []
        for stmt in ast.stmts:
            match stmt:
                case NameStmt(): 
                    ctx.set(CtxKey.NAME, stmt.name)
                case GridSizeStmt():
                    ctx.set(CtxKey.ROWS, stmt.row_size)
                    ctx.set(CtxKey.COLS, stmt.col_size)
                case AllowedNumbersStmt():
                    ctx.set(CtxKey.ALLOWED_NUMBERS, set(stmt.numbers))
                case _:
                    stmts.append(stmt)
        ast.stmts = stmts
