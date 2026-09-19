from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class FileLoc:
    line: int
    col: int
    offset: int

    def __str__(self):
        return f"{self.line}:{self.col}"


# Half-open: [start, end). Carried by tokens and by every AST node.
Loc = tuple[FileLoc, FileLoc]


# For nodes that were never in the source like builtin constraints.
SYNTHETIC: Loc = (FileLoc(1, 1, 0), FileLoc(1, 1, 0))


def merge(*spanned) -> Loc:
    locs = [s if isinstance(s, tuple) else s.loc for s in spanned]
    if not locs:
        raise ValueError("merge() needs at least one location")
    start = min((loc[0] for loc in locs), key=lambda p: p.offset)
    end = max((loc[1] for loc in locs), key=lambda p: p.offset)
    return (start, end)
