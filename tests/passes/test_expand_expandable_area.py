import pytest

from src.ast import (
    AST,
    NameStmt,
    UniquenessStmt,
    Row,
    Column,
    Box,
    Rows,
    Columns,
    Boxes,
)
from src.ast.area import ExpandableArea
from src.compiler_pass.expand_expandable_area import ExpandExpandableAreasPass
from src.compiler_pass.compiler_pass import CtxKey
from tests.helpers import DSLTestCase


def make_ast(area):
    return AST([UniquenessStmt(area)])


GRID_SIZE = 4


class TestExpandExpandableArea(DSLTestCase):
    def setup_method(self):
        super().setup_method()
        self.ctx.set(CtxKey.ROWS, GRID_SIZE)
        self.ctx.set(CtxKey.COLS, GRID_SIZE)
        self.ctx.set(CtxKey.BOX_ROW_SIZE, 2)
        self.ctx.set(CtxKey.BOX_COL_SIZE, 2)

    def run_pass(self, area):
        ast = make_ast(area)
        return ExpandExpandableAreasPass().run(ast, self.ctx)

    def test_expands_rows(self):
        result = self.run_pass(Rows())

        assert result.stmts == [UniquenessStmt(Row(y)) for y in range(GRID_SIZE)]

    def test_expands_columns(self):
        result = self.run_pass(Columns())

        assert result.stmts == [UniquenessStmt(Column(x)) for x in range(GRID_SIZE)]

    def test_expands_boxes(self):
        result = self.run_pass(Boxes())

        assert result.stmts == [UniquenessStmt(Box(num)) for num in range(1, 5)]

    def test_non_expandable_area_passes_through(self):
        result = self.run_pass(Row(1))

        assert result.stmts == [UniquenessStmt(Row(1))]

    def test_non_uniqueness_stmt_passes_through(self):
        ast = AST([NameStmt("Foo")])

        result = ExpandExpandableAreasPass().run(ast, self.ctx)

        assert result.stmts == [NameStmt("Foo")]

    def test_unknown_expandable_area_raises(self):
        class FakeExpandableArea(ExpandableArea):
            pass

        ast = make_ast(FakeExpandableArea())

        with pytest.raises(Exception):
            ExpandExpandableAreasPass().run(ast, self.ctx)
