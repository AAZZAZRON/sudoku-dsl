from __future__ import annotations

import dataclasses
from typing import Iterator

from src.ast.ast import AstNode


def children(node: AstNode) -> list[AstNode]:
    found = []
    for f in dataclasses.fields(node):
        value = getattr(node, f.name)
        if isinstance(value, AstNode):
            found.append(value)
        elif isinstance(value, list):
            found.extend(item for item in value if isinstance(item, AstNode))
    return sorted(found, key=lambda n: n.loc[0].offset)


def walk(node: AstNode) -> Iterator[AstNode]:
    yield node
    for child in children(node):
        yield from walk(child)
