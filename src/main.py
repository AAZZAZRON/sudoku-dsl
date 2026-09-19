"""Runs the compiler over a source file and prints the AST.

    python -m src.main tests/test.sud

`compile_file` is the pipeline. Passes are plain functions with honest
signatures, threaded explicitly -- a transform takes an AST and returns one, an
analysis returns facts and diagnostics. Adding a pass means calling it here and
passing its output to whatever needs it, so the type checker enforces ordering.
"""

import sys
from pathlib import Path

from src.ast import AST, AstNode, Cell, Given, Region, Stmt, Symbol, children
from src.diagnostics import CompileError, Diagnostic, Severity, render
from src.lexer import Lexer
from src.parser import Parser
from src.compiler_pass import *


def compile_file(path: Path) -> tuple[AST, list[Diagnostic]]:
    tokens = Lexer(str(path)).lex()
    ast = Parser(tokens).parse_ast()
    diagnostics: list[Diagnostic] = []

    table, diags = resolve_names(ast)
    diagnostics += diags
    # ast = expand(ast, table)
    diagnostics.sort(key=lambda d: d.loc[0].offset)
    return ast, diagnostics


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


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m src.main <file.sud>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    if not path.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    text = path.read_text()

    try:
        ast, diagnostics = compile_file(path)
    except CompileError as e:
        print(render(e.diagnostic, text, str(path)), file=sys.stderr)
        return 1

    for diag in diagnostics:
        print(render(diag, text, str(path)), file=sys.stderr)
    if any(d.severity is Severity.ERROR for d in diagnostics):
        return 1

    print(dump(ast))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
