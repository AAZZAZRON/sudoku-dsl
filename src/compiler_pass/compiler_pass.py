from abc import ABC, abstractmethod
from src.ast import AST

class CompilerPass(ABC):
    @abstractmethod
    def run(self, ast: AST) -> None:
        pass
    
    