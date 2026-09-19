# List of errors
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from src.source import Loc


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass
class Diagnostic:
    message: str
    loc: Loc
    severity: Severity = Severity.ERROR


class CompileError(Exception):
    def __init__(self, loc: Loc, message: str):
        self.diagnostic = Diagnostic(message, loc)
        super().__init__(message)

def render(diag: Diagnostic, text: str, filename: str = "<input>") -> str:
    start, end = diag.loc
    line_start = text.rfind("\n", 0, start.offset) + 1
    line_end = text.find("\n", start.offset)
    if line_end == -1:
        line_end = len(text)

    # A multi-line span is clipped to its first line; one caret run, not a box.
    width = max(1, min(end.offset, line_end) - start.offset)
    gutter = f"{start.line:>4} | "
    return "\n".join([
        f"{filename}:{start.line}:{start.col}: {diag.severity.value}: {diag.message}",
        gutter + text[line_start:line_end],
        " " * len(gutter) + " " * (start.col - 1) + "^" * width,
    ])
