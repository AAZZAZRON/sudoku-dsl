from __future__ import annotations
from dataclasses import dataclass

from src.ast.area import Area

@dataclass
class Stmt:
    pass

@dataclass
class NameStmt(Stmt):
    name: str

@dataclass
class GridSizeStmt(Stmt):
    row_size: int
    col_size: int

@dataclass
class BoxSizeStmt(Stmt):
    box_row_size: int
    box_col_size: int

@dataclass
class AllowedNumbersStmt(Stmt):
    numbers: list[int]

@dataclass
class UniquenessStmt(Stmt):
    area: Area


@dataclass
class AST:
    stmts: list[Stmt]
