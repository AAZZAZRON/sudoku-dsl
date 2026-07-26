# Area flattening ensures no nested areas exist in the AST. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class AreaFlatteningPass(CompilerPass, ASTVisitor):
    def flatten_area(self, area: list[Area]) -> list[Area]:
        new_area = []
        for nested_area in area:
            if isinstance(nested_area, NestableArea):
                new_area.extend(nested_area.area)
            else:
                new_area.append(nested_area)
        return new_area
    
    def handleRegion(self, region: Region):
        return Region(self.flatten_area(region.area))
    def handleCells(self, cells: Cells):
        return Cells(self.flatten_area(cells.area))

    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
