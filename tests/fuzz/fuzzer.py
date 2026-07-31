# Grammar fuzzer for testing AST semantics. 

from random import random, choices as weighted_choice
from src.ast import *


class Fuzzer:
    area_choices = [(Rows, 1), (Columns, 1), (Row, 1), (Column, 1), (Boxes, 1), (Box, 1), (Cell, 5), (Region, 2), (Cells, 2)]
    unnestable_area_choices = [(Rows, 1), (Columns, 1), (Row, 1), (Column, 1), (Boxes, 1), (Box, 1), (Cell, 5)]
    stmt_choices = [(NameStmt, 1), (GridSizeStmt, 1), (BoxSizeStmt, 1), (AllowedNumbersStmt, 1), (UniquenessStmt, 5)]

    def pick(self, choices: list[tuple[type, int]]) -> type:
        return weighted_choice([c[0] for c in choices], weights=[c[1] for c in choices])[0]
        
    
    def generateArea(self, depth=5) -> Area:
        choice = self.pick(self.area_choices) if depth > 0 else self.pick(self.unnestable_area_choices)
        if choice is Rows: return Rows()
        if choice is Columns: return Columns()
        if choice is Boxes: return Boxes()
        if choice is Row: return Row(row=int(random() * 20))
        if choice is Column: return Column(col=int(random() * 20))
        if choice is Box: return Box(num=int(random() * 20))
        if choice is Cell: return Cell(row=int(random() * 20), col=int(random() * 20))
        if choice is Region: return Region(area=[self.generateArea(depth - 1) for _ in range(int(random() * 5))])
        if choice is Cells: return Cells(area=[self.generateArea(depth - 1) for _ in range(int(random() * 5))])

    def generateStmt(self, depth=5) -> Stmt:
        choice = self.pick(self.stmt_choices)
        if choice is NameStmt: return NameStmt(name=f"var_{int(random() * 100)}")
        if choice is GridSizeStmt: return GridSizeStmt(row_size=int(random() * 20), col_size=int(random() * 20))
        if choice is BoxSizeStmt: return BoxSizeStmt(box_row_size=int(random() * 20), box_col_size=int(random() * 20))
        if choice is AllowedNumbersStmt: return AllowedNumbersStmt(numbers=[int(random() * 10) for _ in range(int(random() * 10))])
        if choice is UniquenessStmt: return UniquenessStmt(self.generateArea(depth - 1))

    def generateAST(self, depth=5) -> AST:
        return AST(stmts=[self.generateStmt(depth) for _ in range(int(random() * 50))])
