# ExpandableArea expansion pass.
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.compiler_pass.exceptions import CompilerPassException
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class ExpandExpandableAreasPass(CompilerPass, ASTVisitor):
    def handleRows(self, rows: Rows):
        raise CompilerPassException(type(self).__name__, "Rows should not be nested inside another area")
    def handleColumns(self, cols: Columns):
        raise CompilerPassException(type(self).__name__, "Columns should not be nested inside another area")
    def handleBoxes(self, boxes: Boxes):
        raise CompilerPassException(type(self).__name__, "Boxes should not be nested inside another area")
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        new_stmts = []
        for stmt in ast.stmts:
            if isinstance(stmt, UniquenessStmt):
                if isinstance(stmt.area, ExpandableArea):
                    match stmt.area:
                        case Rows(): 
                            rows = [Row(y) for y in range(self.ctx.get(CtxKey.ROWS))]
                            new_stmts.extend(UniquenessStmt(area) for area in rows)
                        case Columns(): 
                            cols = [Column(x) for x in range(self.ctx.get(CtxKey.COLS))]
                            new_stmts.extend(UniquenessStmt(area) for area in cols)
                        case Boxes(): 
                            box_cnt = (self.ctx.get(CtxKey.ROWS) // self.ctx.get(CtxKey.BOX_ROW_SIZE)) * (self.ctx.get(CtxKey.COLS) // self.ctx.get(CtxKey.BOX_COL_SIZE))
                            boxes = [Box(num) for num in range(1, box_cnt + 1)]
                            new_stmts.extend(UniquenessStmt(area) for area in boxes)
                        case _: raise CompilerPassException(type(self).__name__, f"Unknown expandable area type: {stmt.area}")
                else:
                    new_stmts.append(stmt)
            else:
                new_stmts.append(stmt)
        return self.traverseAst(AST(new_stmts))
