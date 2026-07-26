from __future__ import annotations
from dataclasses import dataclass

@dataclass
class Area:
    pass

@dataclass
class NestableArea(Area):
    area: list[Area]

@dataclass
class Cell(Area):
    row: int
    col: int
    def __eq__(self, other):
        return isinstance(other, Cell) and self.row == other.row and self.col == other.col

@dataclass
class Rows(Area):
    def __eq__(self, other):
        return isinstance(other, Rows)

@dataclass
class Columns(Area):
    def __eq__(self, other):
        return isinstance(other, Columns)

@dataclass
class Boxes(Area):
    row_size: int
    col_size: int
    def __eq__(self, other):
        return isinstance(other, Boxes) and self.row_size == other.row_size and self.col_size == other.col_size

@dataclass
class Row(Area):
    row: int
    def __eq__(self, other):
        return isinstance(other, Row) and self.row == other.row

@dataclass
class Column(Area):
    col: int
    def __eq__(self, other):
        return isinstance(other, Column) and self.col == other.col

@dataclass
class Box(Area):
    num: int
    def __eq__(self, other):
        return isinstance(other, Box) and self.num == other.num

@dataclass
class Region(NestableArea):
    pass
    # __eq__ is not needed because Regions will never be compared.
    # Other Areas are compared during EliminateDupedAreaPass

@dataclass
class Cells(NestableArea):
    pass
    # __eq__ is not needed because Cells will never be compared.
    # Other Areas are compared during EliminateDupedAreaPass

@dataclass
class Diagonal(Area):
    start: Cell
    end: Cell
    def __eq__(self, other):
        return isinstance(other, Diagonal) and self.start == other.start and self.end == other.end
