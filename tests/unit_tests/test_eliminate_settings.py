from src.ast import AST, NameStmt, GridSizeStmt, BoxSizeStmt, AllowedNumbersStmt, UniquenessStmt, Row
from src.compiler_pass.eliminate_settings import EliminateSettingsPass
from src.compiler_pass.compiler_pass import CtxKey
from tests.helpers import DSLTestCase


class TestEliminateSettings(DSLTestCase):
    def test_eliminates_name_stmt(self):
        keep = UniquenessStmt(Row(1))
        ast = AST([NameStmt("MySudoku"), keep])

        ast = EliminateSettingsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]
        assert self.ctx.get(CtxKey.NAME) == "MySudoku"

    def test_eliminates_grid_size_stmt(self):
        keep = UniquenessStmt(Row(1))
        ast = AST([GridSizeStmt(9, 9), keep])

        ast = EliminateSettingsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]
        assert self.ctx.get(CtxKey.ROWS) == 9
        assert self.ctx.get(CtxKey.COLS) == 9

    def test_eliminates_box_size_stmt(self):
        keep = UniquenessStmt(Row(1))
        ast = AST([GridSizeStmt(9, 9), BoxSizeStmt(3, 3), keep])

        ast = EliminateSettingsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]
        assert self.ctx.get(CtxKey.BOX_ROW_SIZE) == 3
        assert self.ctx.get(CtxKey.BOX_COL_SIZE) == 3

    def test_eliminates_allowed_numbers_stmt(self):
        keep = UniquenessStmt(Row(1))
        ast = AST([AllowedNumbersStmt([1, 2, 3]), keep])

        ast = EliminateSettingsPass().run(ast, self.ctx)

        assert ast.stmts == [keep]
        assert self.ctx.get(CtxKey.ALLOWED_NUMBERS) == {1, 2, 3}
