from src.ast import (
    AST,
    UniquenessStmt,
    NameStmt,
    Region,
    Cells,
    Cell,
    Row,
    Rows,
)
from src.compiler_pass.eliminate_empty_stmts import EliminateEmptyStmtsPass
from tests.helpers import DSLTestCase


class TestEliminateEmptyStmts(DSLTestCase):
    def test_removes_empty_region(self):
        ast = AST([UniquenessStmt(Region([]))])

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == []

    def test_removes_empty_cells(self):
        ast = AST([UniquenessStmt(Cells([]))])

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == []

    def test_keeps_non_empty_region(self):
        keep = UniquenessStmt(Region([Cell(1, 1)]))
        ast = AST([keep])

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]

    def test_keeps_non_nestable_areas(self):
        # Cell/Row/Rows can't be structurally "empty", so they're never eliminated.
        keep = [UniquenessStmt(Cell(1, 1)), UniquenessStmt(Row(2)), UniquenessStmt(Rows())]
        ast = AST(list(keep))

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == keep

    def test_removes_only_empty_stmts_among_others(self):
        keep = UniquenessStmt(Region([Cell(1, 1)]))
        ast = AST([UniquenessStmt(Region([])), keep, UniquenessStmt(Cells([]))])

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]

    def test_non_uniqueness_stmts_are_unaffected(self):
        keep = NameStmt("MySudoku")
        ast = AST([keep, UniquenessStmt(Region([]))])

        ast = EliminateEmptyStmtsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]
