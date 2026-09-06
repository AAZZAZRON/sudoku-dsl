from collections.abc import Iterable, Sequence

from tools.dimacs import Clause

def get_ind(x: int, y: int, n: int) -> int:
    """Return the variable number for cell (x, y) having value n."""
    return 81 * (n - 1) + 9 * (x - 1) + (y - 1) + 1

# inverse
def get_cell(var: int) -> tuple[int, int, int]:
    """Inverse of get_ind: variable number back to (x, y, n)."""
    n, rest = divmod(var - 1, 81)
    x, y = divmod(rest, 9)
    return x + 1, y + 1, n + 1


def one_number_per_cell(x: int, y: int) -> Iterable[Clause]:
    ret = []
    for i in range(9):
        for j in range(i + 1, 9):
            ret.append([-get_ind(x, y, i + 1), -get_ind(x, y, j + 1)])
    ret.append([get_ind(x, y, i + 1) for i in range(9)])
    return ret


def one_number_per_region(region: Sequence[tuple[int, int]]) -> Iterable[Clause]:
    ret = []
    for i in range(len(region)):
        for j in range(i + 1, len(region)):
            for k in range(9):
                ret.append([-get_ind(region[i][0], region[i][1], k + 1),
                            -get_ind(region[j][0], region[j][1], k + 1)])
    return ret

def given(x: int, y: int, n: int) -> Iterable[Clause]:
    return [[get_ind(x, y, n)], [-get_ind(x, y, i + 1) for i in range(9) if i != n - 1]]



def encode_sudoku(puzzle: list[list[int]]) -> list[Clause]:
    """Encode a Sudoku puzzle as a DIMACS CNF formula."""
    clauses: list[Clause] = []
    
    # rules
    for i in range(9):
        for j in range(9):
            clauses.extend(one_number_per_cell(i + 1, j + 1))
    for i in range(9):
        clauses.extend(one_number_per_region([(i + 1, j + 1) for j in range(9)]))  # rows
        clauses.extend(one_number_per_region([(j + 1, i + 1) for j in range(9)]))  # columns
    for i in range(3):
        for j in range(3):
            clauses.extend(one_number_per_region([(3 * i + k + 1, 3 * j + l + 1) for k in range(3) for l in range(3)]))  # boxes

    # givens
    for i in range(9):
        for j in range(9):
            if puzzle[i][j] != 0:
                clauses.extend(given(i + 1, j + 1, puzzle[i][j]))
    return clauses

# python tests/test_classic_sudoku.py tests/classic_sudoku.json tests/out.cnf
if __name__ == "__main__":
    import sys
    import json
    from tools.dimacs import solve, write_dimacs

    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} puzzle.json puzzle.cnf")
        sys.exit(1)

    puzzle_path = sys.argv[1]
    cnf_path = sys.argv[2]

    with open(puzzle_path, "r") as f:
        puzzle = json.load(f)

    clauses = encode_sudoku(puzzle)
    write_dimacs(clauses, cnf_path, n_vars=9 * 9 * 9)

    result = solve(cnf_path)
    print(f"c {len(clauses)} clauses, {result.stats.get('conflicts', 0)} conflicts")
    if not result.sat:
        print(f"s {result.status}")
        sys.exit(1)

    # Exactly one variable per cell is true, so the true literals are the grid.
    grid = [[0] * 9 for _ in range(9)]
    for var in result.true_vars():
        x, y, n = get_cell(var)
        grid[x - 1][y - 1] = n

    for row in grid:
        print(" ".join(str(n) for n in row))
