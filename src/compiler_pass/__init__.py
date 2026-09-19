"""Compiler passes.

Each pass is a plain function with an honest signature. A transform takes the
AST and returns a new one; an analysis takes the AST and returns the facts it
derived plus any diagnostics. Nothing is threaded through a shared context --
`src/main.py` passes artifacts along explicitly, so a pass cannot run before
the pass that produces its input.
"""

from src.compiler_pass.name_resolution import *
