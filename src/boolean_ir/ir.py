from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Expr:
    pass


@dataclass(frozen=True)
class Var(Expr):
    name: str

    def __str__(self):
        return self.name


@dataclass(frozen=True)
class Not(Expr):
    operand: Expr

    def __str__(self):
        return f"~{self.operand}"


@dataclass(frozen=True)
class And(Expr):
    operands: tuple[Expr, ...]

    def __str__(self):
        return "(" + " & ".join(str(o) for o in self.operands) + ")" if self.operands else "true"


@dataclass(frozen=True)
class Or(Expr):
    operands: tuple[Expr, ...]

    def __str__(self):
        return "(" + " | ".join(str(o) for o in self.operands) + ")" if self.operands else "false"


@dataclass(frozen=True)
class Implies(Expr):
    left: Expr
    right: Expr

    def __str__(self):
        return f"({self.left} -> {self.right})"


@dataclass(frozen=True)
class Iff(Expr):
    left: Expr
    right: Expr

    def __str__(self):
        return f"({self.left} <-> {self.right})"


def conj(*exprs: Expr) -> And:
    flat: list[Expr] = []
    for expr in exprs:
        if isinstance(expr, And):
            flat.extend(expr.operands)
        else:
            flat.append(expr)
    return And(tuple(flat))


def disj(*exprs: Expr) -> Or:
    flat: list[Expr] = []
    for expr in exprs:
        if isinstance(expr, Or):
            flat.extend(expr.operands)
        else:
            flat.append(expr)
    return Or(tuple(flat))


def children(expr: Expr) -> tuple[Expr, ...]:
    match expr:
        case Not(operand=operand):
            return (operand,)
        case And(operands=operands) | Or(operands=operands):
            return operands
        case Implies(left=left, right=right) | Iff(left=left, right=right):
            return (left, right)
        case _:
            return ()


def walk(expr: Expr):
    yield expr
    for child in children(expr):
        yield from walk(child)


def variables(expr: Expr) -> list[str]:
    seen = {}
    for node in walk(expr):
        if isinstance(node, Var):
            seen[node.name] = None
    return list(seen)
