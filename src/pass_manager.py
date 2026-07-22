from .compiler_pass import *

class RequestCtx:
    def __init__(self):
        self.ctx = {}
    
    def get(self, key, default=None):
        return self.ctx.get(key, default)

    def set(self, key, value):
        self.ctx[key] = value

class PassManager:
    def __init__(self):
        self.passes = [
            AreaFlatteningPass()
        ]
    
    def run(self, ast):
        for p in self.passes:
            ast = p.run(ast)
        return ast
