from enum import Enum, auto
from dataclasses import dataclass
import re

from src.source import Loc

class TokenKind(Enum):
    # types
    EOF = auto()
    
    IDENTIFIER = auto()
    INTEGER = auto()
    
    LBRACKET = auto()
    RBRACKET = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    EQUALS = auto()
    COMMA = auto()
    SEMICOLON = auto()
    
    # keywords
    REGION = auto()
    CELL = auto()
    GIVEN = auto()
    # UNIQUE = auto()

@dataclass
class Token:
    kind: TokenKind
    lexeme: str
    loc: Loc


# How each kind is named in an error message. Anything missing falls back to
# the enum name, so a new TokenKind is merely ugly rather than broken.
_DISPLAY = {
    TokenKind.EOF: "end of file",
    TokenKind.IDENTIFIER: "an identifier",
    TokenKind.INTEGER: "a number",
    TokenKind.CELL: "a cell",
    TokenKind.LBRACKET: "'['",
    TokenKind.RBRACKET: "']'",
    TokenKind.LPAREN: "'('",
    TokenKind.RPAREN: "')'",
    TokenKind.LBRACE: "'{'",
    TokenKind.RBRACE: "'}'",
    TokenKind.EQUALS: "'='",
    TokenKind.COMMA: "','",
    TokenKind.SEMICOLON: "';'",
    TokenKind.REGION: "'region'",
    TokenKind.GIVEN: "'given'",
}


def describe(kind: TokenKind) -> str:
    return _DISPLAY.get(kind, kind.name.lower())


# Shared by the lexer (to recognise a CELL token) and the parser (to pull the
# row and column back out), so the two can never disagree.
CELL_PATTERN = re.compile(r"^r(\d+)c(\d+)$")
