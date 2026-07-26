# Post: Areas should only be Cell, Cells, or Region. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx, CtxKey
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class EliminateAreaSugarPass(CompilerPass, ASTVisitor):
    def handleRows(self, rows: Rows):
        return Region([
            Region([Cell(x, y) for x in range(self.ctx.get(CtxKey.COLS))])
            for y in range(self.ctx.get(CtxKey.ROWS))
        ])
    def handleColumns(self, cols: Columns):
        return Region([
            Region([Cell(x, y) for y in range(self.ctx.get(CtxKey.ROWS))])
            for x in range(self.ctx.get(CtxKey.COLS))
        ])
    
    def handleBoxes(self, boxes: Boxes):
        assert self.ctx.get(CtxKey.ROWS) % boxes.row_size == 0, "Rows must be divisible by box row size"
        assert self.ctx.get(CtxKey.COLS) % boxes.col_size == 0, "Cols must be divisible by box col size"
        return Region([
            Region([
                Cell(x, y)
                for x in range(box_col * boxes.col_size, (box_col + 1) * boxes.col_size)
                for y in range(box_row * boxes.row_size, (box_row + 1) * boxes.row_size)
            ])
            for box_row in range(self.ctx.get(CtxKey.ROWS) // boxes.row_size)
            for box_col in range(self.ctx.get(CtxKey.COLS) // boxes.col_size)
        ])
    def handleRow(self, row: Row):
        return Region([Cell(x, row.row) for x in range(self.ctx.get(CtxKey.COLS))])
    def handleColumn(self, col: Column):
        return Region([Cell(col.col, y) for y in range(self.ctx.get(CtxKey.ROWS))])
    def handleBox(self, box: Box):
        raise NotImplementedError("Box sugar is not supported yet. Use Boxes instead.")
    def handleDiagonal(self, diagonal: Diagonal):
        start = diagonal.start
        end = diagonal.end
        if abs(start.row - end.row) != abs(start.col - end.col):
            raise Exception("Diagonal must be a straight line")
        if start.row == end.row or start.col == end.col:
            raise Exception("Diagonal cannot be a straight line")
        row_step = 1 if end.row > start.row else -1
        col_step = 1 if end.col > start.col else -1
        return Cells([
            Cell(start.col + i * col_step, start.row + i * row_step)
            for i in range(abs(start.row - end.row) + 1)
        ])
    
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
