import pytest

from src.ast import (
    AST,
    UniquenessStmt,
    Region,
    Cell,
    Row,
    Column,
    Box,
)
from src.compiler_pass.eliminate_area_sugar import EliminateAreaSugarPass
from src.compiler_pass.compiler_pass import CtxKey
from tests.helpers import DSLTestCase


def make_ast(area):
    return AST([UniquenessStmt(area)])


# All tests use a 4x4 grid for brevity.
GRID_SIZE = 4


class TestEliminateAreaSugar(DSLTestCase):
    def setup_method(self):
        super().setup_method()
        self.ctx.set(CtxKey.ROWS, GRID_SIZE)
        self.ctx.set(CtxKey.COLS, GRID_SIZE)
        self.ctx.set(CtxKey.BOX_ROW_SIZE, 2)
        self.ctx.set(CtxKey.BOX_COL_SIZE, 2)

    def run_pass(self, area):
        ast = make_ast(area)
        result = EliminateAreaSugarPass().run(ast, self.ctx)
        return result.stmts[0].area

    def test_row(self):
        result = self.run_pass(Row(2))

        expected = Region([Cell(x, 2) for x in range(GRID_SIZE)])
        assert result == expected

    def test_column(self):
        result = self.run_pass(Column(1))

        expected = Region([Cell(1, y) for y in range(GRID_SIZE)])
        assert result == expected

    def test_box(self):
        box_size = 2
        result = self.run_pass(Box(1))

        expected = Region([Cell(x, y) for y in range(box_size) for x in range(box_size)])
        assert result == expected

    def test_box_second_in_grid(self):
        box_size = 2
        result = self.run_pass(Box(2))

        expected = Region([
            Cell(box_size + x, y) for y in range(box_size) for x in range(box_size)
        ])
        assert result == expected

    def test_box_out_of_bounds_raises(self):
        with pytest.raises(Exception):
            self.run_pass(Box(0))
        with pytest.raises(Exception):
            self.run_pass(Box(5))

    def test_row_inside_region(self):
        result = self.run_pass(Region([Row(0)]))

        expected_row = Region([Cell(x, 0) for x in range(GRID_SIZE)])
        assert result == Region([expected_row])

    def test_column_inside_region(self):
        result = self.run_pass(Region([Column(3)]))

        expected_column = Region([Cell(3, y) for y in range(GRID_SIZE)])
        assert result == Region([expected_column])

    def test_box_inside_region(self):
        box_size = 2
        result = self.run_pass(Region([Box(1)]))

        expected_box = Region([Cell(x, y) for y in range(box_size) for x in range(box_size)])
        assert result == Region([expected_box])

    def test_mixed_sugar_inside_region(self):
        result = self.run_pass(Region([Row(0), Column(3), Box(1)]))

        expected_row = Region([Cell(x, 0) for x in range(GRID_SIZE)])
        expected_column = Region([Cell(3, y) for y in range(GRID_SIZE)])
        box_size = 2
        expected_box = Region([Cell(x, y) for y in range(box_size) for x in range(box_size)])
        assert result == Region([expected_row, expected_column, expected_box])
