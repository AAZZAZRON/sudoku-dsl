from src.ast import AST

from .compiler_pass import *

class PassManager:
    def __init__(self):
        self.passes = [
            EliminateSettingsPass(),
            AreaFlatteningPass(),
            EliminateAreaSugarPass(),
            EliminateDupedAreaPass(),
        ]
        self.rctx = RequestCtx()
    
    def run(self, ast: AST) -> AST:
        for p in self.passes:
            ast = p.run(ast, self.rctx)
        return ast
