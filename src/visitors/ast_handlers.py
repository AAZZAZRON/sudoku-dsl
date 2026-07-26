from src.ast import *

class AstHandlers():
    # handle helpers
    def handleNameStmt(self, stmt: NameStmt) -> Stmt | None:
        return stmt

    def handleGridSizeStmt(self, stmt: GridSizeStmt) -> Stmt | None:
        return stmt

    def handleBoxSizeStmt(self, stmt: BoxSizeStmt) -> Stmt | None:
        return stmt

    def handleAllowedNumbersStmt(self, stmt: AllowedNumbersStmt) -> Stmt | None:
        return stmt

    def handleUniquenessStmt(self, stmt: UniquenessStmt) -> Stmt | None:
        return stmt

    # handle area helpers
    def handleRows(self, area: Rows) -> Area:
        return area

    def handleColumns(self, area: Columns) -> Area:
        return area

    def handleRow(self, area: Row) -> Area:
        return area

    def handleColumn(self, area: Column) -> Area:
        return area

    def handleBoxes(self, area: Boxes) -> Area:
        return area

    def handleBox(self, area: Box) -> Area:
        return area

    def handleCell(self, area: Cell) -> Area:
        return area

    def handleRegion(self, area: Region) -> Area:
        return area
    
    def handleCells(self, area: Cells) -> Area:
        return area
    
    def handleDiagonal(self, area: Diagonal) -> Area:
        return area
