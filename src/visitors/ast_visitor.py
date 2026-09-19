from src.ast import *
from src.visitors.ast_handlers import AstHandlers

class ASTVisitor(AstHandlers):
    def traverseAst(self, ast: AST) -> AST:
        new_stmts = []
        for stmt in ast.stmts:
            match stmt:
                case Stmt():
                    new_stmts.append(self.handleStmt(Stmt(stmt.constraints, self.traverseRegion(stmt.area), loc=stmt.loc)))
        return AST([stmt for stmt in new_stmts if stmt is not None], loc=ast.loc)

    def traverseRegion(self, area: Region) -> Region:
        new_cells = []
        for cell in area.cells:
            new_cells.append(self.traverseCell(cell))
        return self.handleRegion(Region(new_cells, loc=area.loc))

    def traverseCell(self, cell: Cell) -> Cell:
        return self.handleCell(cell)
