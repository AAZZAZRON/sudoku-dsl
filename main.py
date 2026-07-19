from lexing.token import Token
from lexing.lexer import Lexer
from parsing.parser import Parser

if __name__ == "__main__":
    file = input()
    tokens = Lexer(f"tests/{file}.ir").lex()
    print(tokens)
    ast = Parser(tokens).parse()
    print(ast)
