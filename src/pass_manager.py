from ast import AST

from .compiler_pass import *

class PassManager:
    def __init__(self):
        self.passes = [
            EliminateSettingsPass(),
            AreaFlatteningPass(),
            EliminateDupedAreaPass(),
        ]
        self.rctx = RequestCtx()
    
    def run(self, ast: AST) -> None:
        for p in self.passes:
            p.run(ast, self.rctx)
