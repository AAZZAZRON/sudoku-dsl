from dataclasses import dataclass

from src.ast import *
from src.diagnostics import *

BUILTIN_CONSTRAINTS = ("unique",)


@dataclass
class Use:
    symbol: Symbol
    expected: SymbolType


def resolve_names(ast: AST) -> tuple[dict[str, Binding], list[Diagnostic]]:
    table: dict[str, Binding] = {}
    uses: list[Use] = []
    diag: list[Diagnostic] = []

    def declare(symbol: Symbol, kind: SymbolType, node: AstNode):
        prev = table.get(symbol.name)
        if prev is None:
            table[symbol.name] = Binding(kind, symbol.loc, node)
        elif prev.declared_at is SYNTHETIC:
            diag.append(Diagnostic(f"{symbol.name!r} is built in and cannot be redeclared", symbol.loc))
        else:
            diag.append(Diagnostic(f"{symbol.name!r} is already declared at {prev.declared_at[0]}", symbol.loc))
        symbol.binding = table[symbol.name]

    for name in BUILTIN_CONSTRAINTS:
        table[name] = Binding(SymbolType.CONSTRAINT, SYNTHETIC, BuiltInConstraint())

    for stmt in ast.stmts:
        match stmt:
            case Stmt(constraints=constraints, area=area):
                for constraint in constraints:
                    uses.append(Use(constraint, SymbolType.CONSTRAINT))
                match area:
                    case Region(name=Symbol() as declared):
                        declare(declared, SymbolType.REGION, area)
                    case Symbol():
                        uses.append(Use(area, SymbolType.REGION))

    for use in uses:
        binding = table.get(use.symbol.name)
        if binding is None:
            diag.append(Diagnostic(f"undefined name {use.symbol.name!r}", use.symbol.loc))
            continue
        use.symbol.binding = binding
        if binding.kind is not use.expected:
            diag.append(Diagnostic(
                f"{use.symbol.name!r} is a {binding.kind.name.lower()} "
                f"but a {use.expected.name.lower()} is expected here",
                use.symbol.loc,
            ))
    return table, diag
