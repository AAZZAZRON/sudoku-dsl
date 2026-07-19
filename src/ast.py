from __future__ import annotations
from dataclasses import dataclass

# Types
@dataclass
class Area:
    pass

@dataclass
class NestableArea(Area):
    pass

@dataclass
class Cell(Area):
    row: int
    col: int

@dataclass
class Rows(Area):
    pass

@dataclass
class Columns(Area):
    pass

@dataclass
class Boxes(Area):
    row_size: int
    col_size: int

@dataclass
class Row(Area):
    row: int

@dataclass
class Column(Area):
    col: int

@dataclass
class Box(Area):
    num: int

@dataclass
class Region(NestableArea):
    area: list[Area]


# Statements
@dataclass
class Stmt:
    pass

@dataclass
class NameStmt(Stmt):
    name: str

@dataclass
class GridStmt(Stmt):
    row_size: int
    col_size: int

@dataclass
class NumbersStmt(Stmt):
    numbers: list[int]

@dataclass
class UniquenessStmt(Stmt):
    region: Area


# AST
@dataclass
class AST:
    stmts: list[Stmt]
