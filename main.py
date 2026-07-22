from src.tokens import Token
from src.lexer import Lexer
from src.parser import Parser
from src.pass_manager import PassManager
import copy

if __name__ == "__main__":
    file = input()
    tokens = Lexer(f"tests/{file}.ir").lex()
    print(f"Tokens: {tokens}")
    ast = Parser(tokens).parse()
    print(f"AST: {ast}")
    pass_manager = PassManager()
    newAst = copy.deepcopy(ast)
    pass_manager.run(newAst)
    print(f"New AST: {newAst}")
    print(f"Context: {pass_manager.rctx.ctx}")