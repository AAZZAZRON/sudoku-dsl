from abc import abstractmethod

from src.compiler_pass.compiler_pass import RequestCtx
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor
from tests.fuzz.properties.exceptions import PropertyError

class Property(ASTVisitor):
    @abstractmethod
    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.traverseAst(ast)
        return ast


class EliminateSettingsProperty(Property):
    def handleNameStmt(self, stmt: NameStmt):
        raise PropertyError(type(self).__name__, "NameStmt should have been eliminated by EliminateSettingsPass")
    def handleGridSizeStmt(self, stmt: GridSizeStmt):
        raise PropertyError(type(self).__name__, "GridSizeStmt should have been eliminated by EliminateSettingsPass")
    def handleBoxSizeStmt(self, stmt: BoxSizeStmt):
        raise PropertyError(type(self).__name__, "BoxSizeStmt should have been eliminated by EliminateSettingsPass")
    def handleAllowedNumbersStmt(self, stmt: AllowedNumbersStmt):
        raise PropertyError(type(self).__name__, "AllowedNumbersStmt should have been eliminated by EliminateSettingsPass")


class ExpandExpandableAreasProperty(Property):
    def handleRows(self, area: Rows):
        raise PropertyError(type(self).__name__, "Rows should have been eliminated by ExpandExpandableAreasPass")
    def handleColumns(self, area: Columns):
        raise PropertyError(type(self).__name__, "Cols should have been eliminated by ExpandExpandableAreasPass")
    def handleBoxes(self, area: Boxes):
        raise PropertyError(type(self).__name__, "Boxes should have been eliminated by ExpandExpandableAreasPass")


class EliminateAreaSugarProperty(Property):
    def handleRow(self, area: Row):
        raise PropertyError(type(self).__name__, "Row should have been eliminated by EliminateAreaSugarPass")
    def handleColumn(self, area: Column):
        raise PropertyError(type(self).__name__, "Column should have been eliminated by EliminateAreaSugarPass")
    def handleBox(self, area: Box):
        raise PropertyError(type(self).__name__, "Box should have been eliminated by EliminateAreaSugarPass")
    # TODO: handle diagonal?


class AreaFlatteningProperty(Property):
    def handleRegion(self, area: Region):
        if any(isinstance(a, (Region, Cells)) for a in area.area):
            raise PropertyError(type(self).__name__, "Region should not contain Region or Cells")
    def handleCells(self, area: Cells):
        if any(isinstance(a, (Region, Cells)) for a in area.area):
            raise PropertyError(type(self).__name__, "Cells should not contain Region or Cells")


class EliminateDupedAreaProperty(Property):
    def handleRegion(self, area: Region):
        seen = set()
        for a in area.area:
            if isinstance(a, Cell):
                if (a.col, a.row) in seen:
                    raise PropertyError(type(self).__name__, f"Duplicate Cell found in Region: {a}")
                seen.add((a.col, a.row))
            else:
                raise PropertyError(type(self).__name__, f"Region should only contain Cell objects, found: {a}")

    def handleCells(self, area: Cells):
        seen = set()
        for a in area.area:
            if isinstance(a, Cell):
                if (a.col, a.row) in seen:
                    raise PropertyError(type(self).__name__, f"Duplicate Cell found in Cells: {a}")
                seen.add((a.col, a.row))
            else:
                raise PropertyError(type(self).__name__, f"Cells should only contain Cell objects, found: {a}")


class EliminateEmptyStmtsProperty(Property):
    def handleRegion(self, area: Region):
        if len(area.area) == 0:
            raise PropertyError(type(self).__name__, "Region should not be empty")
    def handleCells(self, area: Cells):
        if len(area.area) == 0:
            raise PropertyError(type(self).__name__, "Cells should not be empty")
