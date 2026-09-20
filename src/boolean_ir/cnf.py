from src.boolean_ir.ir import *

Literal = tuple[str, bool]


def literal(expr: Expr) -> Literal:
    match expr:
        case Var(name=name):
            return name, True
        case Not(operand=Var(name=name)):
            return name, False
        case _:
            raise ValueError(f"expected a literal, found {expr}")


def clause(expr: Expr) -> list[Literal]:
    match expr:
        case Or(operands=operands):
            return [literal(o) for o in operands]
        case _:
            return [literal(expr)]


def to_clauses(expr: Expr) -> list[list[Literal]]:
    match expr:
        case And(operands=operands):
            return [clause(o) for o in operands]
        case _:
            return [clause(expr)]
