# Post: Areas should only be Cell, Cells, or Region. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.compiler_pass.exceptions import CompilerPassException
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateAreaSugarPass(CompilerPass, ASTVisitor):
    def handleRow(self, row: Row):
        return Region([Cell(x, row.row) for x in range(self.ctx.get(CtxKey.COLS))])
    def handleColumn(self, col: Column):
        return Region([Cell(col.col, y) for y in range(self.ctx.get(CtxKey.ROWS))])
    def handleBox(self, box: Box):
        row_size = self.ctx.get(CtxKey.ROWS) // self.ctx.get(CtxKey.BOX_ROW_SIZE)
        col_size = self.ctx.get(CtxKey.COLS) // self.ctx.get(CtxKey.BOX_COL_SIZE)
        num_boxes = row_size * col_size
        if box.num < 1 or box.num > num_boxes:
            raise CompilerPassException(type(self).__name__, f"Box number {box.num} is out of bounds. Must be between 1 and {num_boxes}")
        start_row = ((box.num - 1) // col_size) * self.ctx.get(CtxKey.BOX_ROW_SIZE)
        start_col = ((box.num - 1) % col_size) * self.ctx.get(CtxKey.BOX_COL_SIZE)
        return Region([
            Cell(start_col + x, start_row + y)
            for y in range(self.ctx.get(CtxKey.BOX_ROW_SIZE))
            for x in range(self.ctx.get(CtxKey.BOX_COL_SIZE))
        ])

    def handleDiagonal(self, diagonal: Diagonal):
        start = diagonal.start
        end = diagonal.end
        if abs(start.row - end.row) != abs(start.col - end.col):
            raise CompilerPassException(type(self).__name__, "Diagonal must be a straight line")
        if start.row == end.row or start.col == end.col:
            raise CompilerPassException(type(self).__name__, "Diagonal cannot be a straight line")
        row_step = 1 if end.row > start.row else -1
        col_step = 1 if end.col > start.col else -1
        return Cells([
            Cell(start.col + i * col_step, start.row + i * row_step)
            for i in range(abs(start.row - end.row) + 1)
        ])
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
