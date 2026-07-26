# Area flattening ensures no nested areas exist in the AST. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor

class MyCustomPass(CompilerPass, ASTVisitor):
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
