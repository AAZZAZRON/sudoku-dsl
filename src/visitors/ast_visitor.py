from src.ast import *
from src.visitors.ast_handlers import AstHandlers

class ASTVisitor(AstHandlers):
    def traverseAst(self, ast: AST) -> AST:
        new_stmts = []
        for stmt in ast.stmts:
            match stmt:
                case NameStmt(): new_stmts.append(self.handleNameStmt(stmt))
                case GridSizeStmt(): new_stmts.append(self.handleGridSizeStmt(stmt))
                case BoxSizeStmt(): new_stmts.append(self.handleBoxSizeStmt(stmt))
                case AllowedNumbersStmt(): new_stmts.append(self.handleAllowedNumbersStmt(stmt))
                case UniquenessStmt():
                    new_stmts.append(self.handleUniquenessStmt(UniquenessStmt(self.traverseArea(stmt.area))))
            print(new_stmts)
        return AST([stmt for stmt in new_stmts if stmt is not None])

    def traverseArea(self, area: Area) -> Area:
        match area:
            case Rows(): return self.handleRows(area)
            case Columns(): return self.handleColumns(area)
            case Row(): return self.handleRow(area)
            case Column(): return self.handleColumn(area)
            case Boxes(): return self.handleBoxes(area)
            case Box(): return self.handleBox(area)
            case Cell(): return self.handleCell(area)
            case Region():
                new_area = []
                for nested_area in area.area:
                    new_area.append(self.traverseArea(nested_area))
                return self.handleRegion(Region(new_area))
            case Cells():
                new_area = []
                for nested_area in area.area:
                    new_area.append(self.traverseArea(nested_area))
                return self.handleCells(Cells(new_area))
            case Diagonal():
                new_start = self.traverseArea(area.start)
                new_end = self.traverseArea(area.end)
                return self.handleDiagonal(Diagonal(new_start, new_end))

