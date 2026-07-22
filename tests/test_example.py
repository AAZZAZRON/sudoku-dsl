from src.ast import NameStmt, GridSizeStmt
from tests.helpers import DSLTestCase


class TestExample(DSLTestCase):
    """Demonstrates how to use DSLTestCase. Delete once you've written real tests."""

    def test_name_and_grid_statements(self):
        ast = self.parse_source("name Foo; grid 4 by 4;")
        assert ast.stmts == [NameStmt("Foo"), GridSizeStmt(4, 4)]
