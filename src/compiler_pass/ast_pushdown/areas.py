from src.ast import *


def area_cells(area: Region | Symbol) -> list[Cell] | None:
    match area:
        case Region(cells=cells):
            return cells
        case Symbol(binding=Binding(node=Region(cells=cells))):
            return cells
        case _:
            return None
