from src.tokens import Token
from src.lexer import Lexer
from src.parser import Parser
from src.pass_manager import PassManager
import copy

if __name__ == "__main__":
    file = input()
    tokens = Lexer(f"tests/{file}.ir").lex()
    print(tokens)
    ast = Parser(tokens).parse()
    print(ast)
    pass_manager = PassManager()
    newAst = copy.deepcopy(ast)
    pass_manager.run(newAst)
    print(newAst)