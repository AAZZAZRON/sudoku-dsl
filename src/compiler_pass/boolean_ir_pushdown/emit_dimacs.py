from pathlib import Path
from typing import Iterable

from src.boolean_ir import *
from tools.dimacs import write_dimacs


def to_dimacs(expr: Expr) -> list[list[int]]:
    return [[int(name) if positive else -int(name) for name, positive in cl]
            for cl in to_clauses(expr)]


def emit_dimacs(expr: Expr, path: str | Path, n_vars: int | None = None,
                comments: Iterable[str] = ()) -> Path:
    return write_dimacs(to_dimacs(expr), path, n_vars, comments)
