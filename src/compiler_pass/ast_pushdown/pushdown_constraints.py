from src.ast import *
from src.boolean_ir import *
from src.cells import *
from src.compiler_pass.ast_pushdown.areas import area_cells
from src.diagnostics import *


def at_most_one(names: list[str]) -> list[Or]:
    return [Or((Not(Var(a)), Not(Var(b))))
            for i, a in enumerate(names) for b in names[i + 1:]]


def exactly_one(names: list[str]) -> list[Or]:
    return [Or(tuple(Var(name) for name in names))] + at_most_one(names)


def grid_axioms() -> And:
    return conj(*[clause
                  for row in VALUES for col in VALUES
                  for clause in exactly_one([cell_var(row, col, v) for v in VALUES])])


def unique(cells: list[Cell]) -> list[Or]:
    cells = list(dict.fromkeys(cells))
    return [clause
            for value in VALUES
            for clause in at_most_one([cell_var(c.row, c.col, value) for c in cells])]


def pushdown_constraints(ast: AST) -> tuple[And, list[Diagnostic]]:
    clauses: list[Or] = []
    diag: list[Diagnostic] = []

    for stmt in ast.stmts:
        if not isinstance(stmt, Stmt):
            continue
        cells = area_cells(stmt.area)
        if cells is None:
            continue

        for symbol in stmt.constraints:
            if symbol.binding is None:
                continue
            if symbol.binding.declared_at is not SYNTHETIC:
                diag.append(Diagnostic(
                    "user-defined constraints are not supported yet", symbol.loc))
            elif symbol.name == "unique":
                clauses += unique(cells)
            else:
                diag.append(Diagnostic(
                    f"no lowering for builtin {symbol.name!r}", symbol.loc))

    return And(tuple(clauses)), diag
