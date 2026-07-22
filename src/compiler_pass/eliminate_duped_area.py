# ensure cells in an area are unique 
# NOTE: must run after area_flattening
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *

class EliminateDupedAreaPass(CompilerPass):
    def run(self, ast: AST, ctx: RequestCtx) -> None:
        for stmt in ast.stmts:
            match stmt:
                case UniquenessStmt() if isinstance(stmt.region, Region):
                    deduped = []
                    for area in stmt.region.area:
                        if area not in deduped:
                            deduped.append(area)
                    stmt.region.area = deduped
