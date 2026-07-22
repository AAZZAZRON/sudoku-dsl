from .compiler_pass import *

class PassManager:
    def __init__(self):
        self.passes = [
            EliminateSettingsPass(),
            AreaFlatteningPass(),
            EliminateDupedAreaPass(),
        ]
        self.ctx = RequestCtx()
    
    def run(self, ast):
        for p in self.passes:
            ast = p.run(ast)
        return ast
