from src.boolean_ir import *
from src.cells import GRID_VARS, var_number


def rename_variables(expr: Expr) -> tuple[Expr, dict[str, int]]:
    numbering: dict[str, int] = {}
    fresh = GRID_VARS

    def number(name: str) -> int:
        nonlocal fresh
        if name not in numbering:
            fixed = var_number(name)
            if fixed is None:
                fresh += 1
                fixed = fresh
            numbering[name] = fixed
        return numbering[name]

    def rename(e: Expr) -> Expr:
        match e:
            case Var(name=name):
                return Var(str(number(name)))
            case Not(operand=operand):
                return Not(rename(operand))
            case And(operands=operands):
                return And(tuple(rename(o) for o in operands))
            case Or(operands=operands):
                return Or(tuple(rename(o) for o in operands))
            case Implies(left=left, right=right):
                return Implies(rename(left), rename(right))
            case Iff(left=left, right=right):
                return Iff(rename(left), rename(right))
            case _:
                raise ValueError(f"cannot rename {e}")

    return rename(expr), numbering
