import pytest

from src.ast import AST, UniquenessStmt, Region, Cell
from src.compiler_pass.check_region_connectiveness import CheckRegionConnectivenessPass
from tests.helpers import DSLTestCase


def make_ast(area):
    return AST([UniquenessStmt(Region(area))])


class TestCheckRegionConnectiveness(DSLTestCase):
    def run_pass(self, area):
        ast = make_ast(area)
        return CheckRegionConnectivenessPass().run(ast, self.ctx)

    def test_connected_region_passes_through_unchanged(self):
        area = [Cell(0, 0), Cell(1, 0), Cell(1, 1)]

        result = self.run_pass(area)

        assert result.stmts == [UniquenessStmt(Region(area))]

    def test_single_cell_region_is_connected(self):
        area = [Cell(2, 2)]

        result = self.run_pass(area)

        assert result.stmts == [UniquenessStmt(Region(area))]

    def test_disconnected_region_raises(self):
        area = [Cell(0, 0), Cell(5, 5)]

        with pytest.raises(Exception):
            self.run_pass(area)

    def test_diagonally_adjacent_cells_are_not_connected(self):
        # Connectivity is based on orthogonal (up/down/left/right) moves only.
        area = [Cell(0, 0), Cell(1, 1)]

        with pytest.raises(Exception):
            self.run_pass(area)
