import re

SIZE = 9
VALUES = range(1, SIZE + 1)
GRID_VARS = SIZE * SIZE * SIZE

CELL_VAR = re.compile(r"^r([1-9])c([1-9])n([1-9])$")


def cell_var(row: int, col: int, value: int) -> str:
    return f"r{row}c{col}n{value}"


def var_number(name: str) -> int | None:
    match = CELL_VAR.match(name)
    if match is None:
        return None
    row, col, value = (int(g) for g in match.groups())
    return SIZE * SIZE * (row - 1) + SIZE * (col - 1) + value


def var_cell(number: int) -> tuple[int, int, int]:
    row, rest = divmod(number - 1, SIZE * SIZE)
    col, value = divmod(rest, SIZE)
    return row + 1, col + 1, value + 1


def in_grid(cell) -> bool:
    return 1 <= cell.row <= SIZE and 1 <= cell.col <= SIZE
