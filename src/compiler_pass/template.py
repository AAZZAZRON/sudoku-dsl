# Area flattening ensures no nested areas exist in the AST. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *

class MyCustomPass(CompilerPass):
    def run(self, ast: AST, ctx: RequestCtx) -> None:
        pass