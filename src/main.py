import sys
from pathlib import Path

from src.ast import AST, AstNode, Cell, Given, Region, Stmt, Symbol, children
from src.boolean_ir import And, conj
from src.cells import GRID_VARS, SIZE, var_cell
from src.compiler_pass import *
from src.diagnostics import CompileError, Diagnostic, Severity, render
from src.lexer import Lexer
from src.parser import Parser
from tools.dimacs import Result, solve


def compile_file(path: Path) -> tuple[AST, And, list[Diagnostic]]:
    tokens = Lexer(str(path)).lex()
    ast = Parser(tokens).parse_ast()
    diagnostics: list[Diagnostic] = []

    table, diags = resolve_names(ast)
    diagnostics += diags
    diagnostics += check_region_correctness(ast)

    ir = And(())
    if not any(d.severity is Severity.ERROR for d in diagnostics):
        constraints, diags = pushdown_constraints(ast)
        diagnostics += diags
        ir = conj(grid_axioms(), constraints, pushdown_givens(ast))

    diagnostics.sort(key=lambda d: d.loc[0].offset)
    return ast, ir, diagnostics


def label(node: AstNode) -> str:
    match node:
        case Cell(row=r, col=c): return f"Cell r{r}c{c}"
        case Symbol(name=n):     return f"Symbol {n!r}"
        case Region(cells=cs):   return f"Region ({len(cs)} cells)"
        case Given(value=v):     return f"Given (= {v})"
        case Stmt():             return "Stmt"
        case AST(stmts=ss):      return f"AST ({len(ss)} stmts)"
        case _:                  return type(node).__name__


def dump(node: AstNode, depth: int = 0) -> str:
    line = f"{'  ' * depth + label(node):<40} {node.loc[0]}-{node.loc[1]}"
    return "\n".join([line] + [dump(c, depth + 1) for c in children(node)])


def to_grid(result: Result) -> list[list[int]]:
    grid = [[0] * SIZE for _ in range(SIZE)]
    for var in result.true_vars():
        row, col, value = var_cell(var)
        grid[row - 1][col - 1] = value
    return grid


# python -m src.main tests/classic.sud tests/classic.cnf
def main(argv: list[str]) -> int:
    if not 1 <= len(argv) <= 2:
        print(f"usage: python -m src.main puzzle.sud [puzzle.cnf]", file=sys.stderr)
        return 2

    source = Path(argv[0])
    cnf_path = Path(argv[1]) if len(argv) == 2 else source.with_suffix(".cnf")
    if not source.is_file():
        print(f"error: no such file: {source}", file=sys.stderr)
        return 2
    text = source.read_text()

    try:
        ast, ir, diagnostics = compile_file(source)
    except CompileError as e:
        print(render(e.diagnostic, text, str(source)), file=sys.stderr)
        return 1

    for diag in diagnostics:
        print(render(diag, text, str(source)), file=sys.stderr)
    if any(d.severity is Severity.ERROR for d in diagnostics):
        return 1

    print(dump(ast))
    for clause in ir.operands:
        print(clause)

    numbered, numbering = rename_variables(ir)
    emit_dimacs(numbered, cnf_path, n_vars=GRID_VARS, comments=[f"compiled from {source}"])

    result = solve(cnf_path)
    print(f"c {len(ir.operands)} clauses, {result.stats.get('conflicts', 0)} conflicts")
    if not result.sat:
        print(f"s {result.status}")
        return 1

    grid = to_grid(result)
    for row in grid:
        print(" ".join(str(value) for value in row))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
