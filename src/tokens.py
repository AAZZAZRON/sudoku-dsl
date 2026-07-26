from enum import Enum, auto
from dataclasses import dataclass

class TokenKind(Enum):
    # types
    EOF = auto()
    
    IDENTIFIER = auto()
    INTEGER = auto()
    
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    SEMICOLON = auto()
    
    # keywords
    NAME = auto()
    GRID = auto()
    BOXSIZE = auto()
    UNIQUE = auto()
    NUMBERS = auto()
    BY = auto()
    TO = auto()
    
    # area
    REGION = auto()
    CELLS = auto()
    CELL = auto()
    DIAGONAL = auto()
    ROWS = auto()
    ROW = auto()
    COLUMNS = auto()
    COLUMN = auto()
    BOXES = auto()
    BOX = auto()
    
    
@dataclass
class Token:
    kind: TokenKind
    lexeme: str

