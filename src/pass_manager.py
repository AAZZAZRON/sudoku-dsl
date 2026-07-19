from .compiler_pass import *

class PassManager:
    def __init__(self):
        self.passes = [
            AreaFlatteningPass()
        ]
    
    def run(self, ast):
        for p in self.passes:
            ast = p.run(ast)
        return ast
