# Removes UniquenessStmts whose area is empty (e.g. Region([]) or Cells([])).
# Must run after area_flattening/eliminate_duped_area, before check_region_connectiveness,
# since an empty area has no cell to seed a connectivity check with.
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateEmptyStmtsPass(CompilerPass, ASTVisitor):
    def handleUniquenessStmt(self, stmt: UniquenessStmt):
        if isinstance(stmt.area, NestableArea) and len(stmt.area.area) == 0:
            return None
        return stmt

    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
