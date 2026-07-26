# ensure cells in an area are unique 
# NOTE: must run after area_flattening
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateDupedAreaPass(CompilerPass, ASTVisitor):
    def handleRegion(self, region: Region): # O(N^2)
        deduped = []
        for area in region.area:
            if area not in deduped:
                deduped.append(area)
        return Region(deduped)
    def handleCells(self, cells: Cells): # O(N^2)
        deduped = []
        for area in cells.area:
            if area not in deduped:
                deduped.append(area)
        return Cells(deduped)

    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
