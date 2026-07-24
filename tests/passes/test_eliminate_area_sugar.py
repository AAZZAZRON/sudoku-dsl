from src.ast import (
    AST,
    UniquenessStmt,
    Region,
    Cell,
    Row,
    Column,
    Rows,
    Columns,
    Boxes,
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

    def run_pass(self, area):
        ast = make_ast(area)
        result = EliminateAreaSugarPass().run(ast, self.ctx)
        return result.stmts[0].area

    def test_rows(self):
        result = self.run_pass(Rows())

        expected = Region([
            Region([Cell(x, y) for x in range(GRID_SIZE)])
            for y in range(GRID_SIZE)
        ])
        assert result == expected

    def test_columns(self):
        result = self.run_pass(Columns())

        expected = Region([
            Region([Cell(x, y) for y in range(GRID_SIZE)])
            for x in range(GRID_SIZE)
        ])
        assert result == expected

    def test_row(self):
        result = self.run_pass(Row(2))

        expected = Region([Cell(x, 2) for x in range(GRID_SIZE)])
        assert result == expected

    def test_column(self):
        result = self.run_pass(Column(1))

        expected = Region([Cell(1, y) for y in range(GRID_SIZE)])
        assert result == expected

    def test_boxes(self):
        box_size = 2
        result = self.run_pass(Boxes(box_size, box_size))

        expected = Region([
            Region([
                Cell(x, y)
                for x in range(box_col * box_size, (box_col + 1) * box_size)
                for y in range(box_row * box_size, (box_row + 1) * box_size)
            ])
            for box_row in range(GRID_SIZE // box_size)
            for box_col in range(GRID_SIZE // box_size)
        ])
        assert result == expected

    def test_rows_inside_region(self):
        result = self.run_pass(Region([Rows()]))

        expected_rows = Region([
            Region([Cell(x, y) for x in range(GRID_SIZE)])
            for y in range(GRID_SIZE)
        ])
        assert result == Region([expected_rows])

    def test_columns_inside_region(self):
        result = self.run_pass(Region([Columns()]))

        expected_columns = Region([
            Region([Cell(x, y) for y in range(GRID_SIZE)])
            for x in range(GRID_SIZE)
        ])
        assert result == Region([expected_columns])

    def test_row_inside_region(self):
        result = self.run_pass(Region([Row(0)]))

        expected_row = Region([Cell(x, 0) for x in range(GRID_SIZE)])
        assert result == Region([expected_row])

    def test_column_inside_region(self):
        result = self.run_pass(Region([Column(3)]))

        expected_column = Region([Cell(3, y) for y in range(GRID_SIZE)])
        assert result == Region([expected_column])

    def test_boxes_inside_region(self):
        box_size = 2
        result = self.run_pass(Region([Boxes(box_size, box_size)]))

        expected_boxes = Region([
            Region([
                Cell(x, y)
                for x in range(box_col * box_size, (box_col + 1) * box_size)
                for y in range(box_row * box_size, (box_row + 1) * box_size)
            ])
            for box_row in range(GRID_SIZE // box_size)
            for box_col in range(GRID_SIZE // box_size)
        ])
        assert result == Region([expected_boxes])

    def test_mixed_sugar_inside_region(self):
        result = self.run_pass(Region([Row(0), Column(3), Boxes(2, 2)]))

        expected_row = Region([Cell(x, 0) for x in range(GRID_SIZE)])
        expected_column = Region([Cell(3, y) for y in range(GRID_SIZE)])
        box_size = 2
        expected_boxes = Region([
            Region([
                Cell(x, y)
                for x in range(box_col * box_size, (box_col + 1) * box_size)
                for y in range(box_row * box_size, (box_row + 1) * box_size)
            ])
            for box_row in range(GRID_SIZE // box_size)
            for box_col in range(GRID_SIZE // box_size)
        ])
        assert result == Region([expected_row, expected_column, expected_boxes])
