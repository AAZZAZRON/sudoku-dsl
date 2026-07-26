# ExpandableArea expansion pass.
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.ast import *

class ExpandExpandableAreasPass(CompilerPass):
    def handleRows(self, rows: Rows):
        return [Row(y) for y in range(self.ctx.get(CtxKey.ROWS))]
    def handleColumns(self, cols: Columns):
        return [Column(x) for x in range(self.ctx.get(CtxKey.COLS))]
    def handleBoxes(self, boxes: Boxes):
        box_cnt = (self.ctx.get(CtxKey.ROWS) // self.ctx.get(CtxKey.BOX_ROW_SIZE)) * (self.ctx.get(CtxKey.COLS) // self.ctx.get(CtxKey.BOX_COL_SIZE))
        return [Box(num) for num in range(1, box_cnt + 1)]
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        new_stmts = []
        for stmt in ast.stmts:
            if isinstance(stmt, UniquenessStmt):
                if isinstance(stmt.area, ExpandableArea):
                    match stmt.area:
                        case Rows(): new_stmts.extend(UniquenessStmt(area) for area in self.handleRows(stmt.area))
                        case Columns(): new_stmts.extend(UniquenessStmt(area) for area in self.handleColumns(stmt.area))
                        case Boxes(): new_stmts.extend(UniquenessStmt(area) for area in self.handleBoxes(stmt.area))
                        case _: raise Exception(f"Unknown expandable area type: {stmt.area}")
                else:
                    new_stmts.append(stmt)
            else:
                new_stmts.append(stmt)
        return AST(new_stmts)
