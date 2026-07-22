# Area flattening ensures no nested areas exist in the AST. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *

class AreaFlatteningPass(CompilerPass):
    def flatten_area(self, area: NestableArea) -> list[Area]:
        print(area)
        new_area = []
        for nested_area in area.area:
            if isinstance(nested_area, NestableArea):
                new_area.extend(self.flatten_area(nested_area))
            else:
                new_area.append(nested_area)
        return new_area

    def run(self, ast: AST, ctx: RequestCtx) -> None:
        for stmt in ast.stmts:
            match stmt:
                case UniquenessStmt() if isinstance(stmt.region, NestableArea):
                    stmt.region.area = self.flatten_area(stmt.region)
