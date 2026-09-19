from src.ast import *

class AstHandlers():
    # handle stmt helpers
    def handleStmt(self, stmt: Stmt) -> Stmt | None:
        return stmt

    # handle area helpers
    def handleRegion(self, area: Region) -> Region:
        return area

    def handleCell(self, area: Cell) -> Cell:
        return area
