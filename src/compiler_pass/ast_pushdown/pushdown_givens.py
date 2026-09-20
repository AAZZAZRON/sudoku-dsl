from src.ast import *
from src.boolean_ir import *
from src.cells import *


def pushdown_givens(ast: AST) -> And:
    clauses: list[Or] = []

    for stmt in ast.stmts:
        match stmt:
            case Given(cell=cell, value=value):
                clauses.append(Or((Var(cell_var(cell.row, cell.col, value)),)))

    return And(tuple(clauses))
