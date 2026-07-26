from __future__ import annotations
from dataclasses import dataclass

@dataclass
class Area:
    pass

@dataclass
class ExpandableArea(Area):
    pass

@dataclass
class NonExpandableArea(Area):
    pass

@dataclass
class NestableArea(NonExpandableArea):
    area: list[NonExpandableArea | NestableArea]

@dataclass
class Cell(NonExpandableArea):
    row: int
    col: int
    def __eq__(self, other):
        return isinstance(other, Cell) and self.row == other.row and self.col == other.col
    def __hash__(self):
        return hash((self.row, self.col))

@dataclass
class Rows(ExpandableArea):
    def __eq__(self, other):
        return isinstance(other, Rows)

@dataclass
class Columns(ExpandableArea):
    def __eq__(self, other):
        return isinstance(other, Columns)

@dataclass
class Boxes(ExpandableArea):
    def __eq__(self, other):
        return isinstance(other, Boxes)

@dataclass
class Row(NonExpandableArea):
    row: int
    def __eq__(self, other):
        return isinstance(other, Row) and self.row == other.row

@dataclass
class Column(NonExpandableArea):
    col: int
    def __eq__(self, other):
        return isinstance(other, Column) and self.col == other.col

@dataclass
class Box(NonExpandableArea):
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
class Diagonal(NonExpandableArea):
    start: Cell
    end: Cell
    def __eq__(self, other):
        return isinstance(other, Diagonal) and self.start == other.start and self.end == other.end
