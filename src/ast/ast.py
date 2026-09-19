from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum, auto

from src.source import *


@dataclass
class AstNode:
    loc: Loc = field(kw_only=True, compare=False)


@dataclass
class Cell(AstNode):
    row: int
    col: int
    def __eq__(self, other):
        return isinstance(other, Cell) and self.row == other.row and self.col == other.col
    def __hash__(self):
        return hash((self.row, self.col))

class SymbolType(Enum):
    REGION = auto()
    CONSTRAINT = auto()


@dataclass
class Binding:
    kind: SymbolType
    declared_at: Loc
    node: AstNode


@dataclass
class Symbol(AstNode):
    name: str
    binding: Binding | None = field(default=None, compare=False, repr=False)

@dataclass
class Region(AstNode):
    cells: list[Cell]
    # Anonymous unless the source wrote `region <name> { ... }`.
    name: Symbol | None = None


@dataclass
class Given(AstNode):
    cell: Cell
    value: int


@dataclass
class Constraint(AstNode):
    pass

@dataclass
class BuiltInConstraint(Constraint):
    loc: Loc = field(kw_only=True, compare=False, default=SYNTHETIC)

@dataclass
class UserConstraint(Constraint):
    name: Symbol


@dataclass
class Stmt(AstNode):
    constraints: list[Symbol]

    area: Region | Symbol

    def __post_init__(self):
        if not self.constraints:
            raise ValueError("Stmt requires at least one identifier")


@dataclass
class AST(AstNode):
    stmts: list[Stmt | Given]
