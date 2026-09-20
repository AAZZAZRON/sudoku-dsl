from src.ast import *
from src.cells import *
from src.compiler_pass.ast_pushdown.areas import area_cells
from src.diagnostics import *


def check_cells(cells: list[Cell]) -> list[Diagnostic]:
    diag: list[Diagnostic] = []
    seen: set[Cell] = set()
    for cell in cells:
        if not in_grid(cell):
            diag.append(Diagnostic(
                f"cell r{cell.row}c{cell.col} is outside the {SIZE}x{SIZE} grid", cell.loc))
        elif cell in seen:
            diag.append(Diagnostic(
                f"cell r{cell.row}c{cell.col} appears twice in this area",
                cell.loc, Severity.WARNING))
        else:
            seen.add(cell)
    return diag


def check_region_correctness(ast: AST) -> list[Diagnostic]:
    diag: list[Diagnostic] = []

    for stmt in ast.stmts:
        match stmt:
            case Stmt(area=area):
                cells = area_cells(area)
                if cells is not None:
                    diag += check_cells(cells)
            case Given(cell=cell, value=value):
                if not in_grid(cell):
                    diag.append(Diagnostic(
                        f"cell r{cell.row}c{cell.col} is outside the {SIZE}x{SIZE} grid",
                        cell.loc))
                elif value not in VALUES:
                    diag.append(Diagnostic(
                        f"{value} is not a value in 1..{SIZE}", stmt.loc))

    return diag
