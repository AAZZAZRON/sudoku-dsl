from src.ast import (
    AST,
    UniquenessStmt,
    Region,
    Cell,
    Row,
    Column,
    Rows,
    Columns,
    Box,
    Boxes,
)
from src.compiler_pass.area_flattening import AreaFlatteningPass
from tests.helpers import DSLTestCase


def make_ast(region):
    return AST([UniquenessStmt(region)])


class TestAreaFlattening(DSLTestCase):
    def test_no_nesting(self):
        leaves = [Cell(2, 3), Rows(), Columns(), Boxes(3, 3), Row(5), Column(6), Box(7)]
        ast = make_ast(Region(list(leaves)))

        ast = AreaFlatteningPass().run(ast, self.ctx)

        assert ast.stmts[0].area.area == leaves

    def test_flattens_once(self):
        ast = make_ast(
            Region(
                [
                    Cell(4, 4),
                    Region([Rows(), Columns()]),
                    Boxes(2, 2),
                ]
            )
        )

        ast = AreaFlatteningPass().run(ast, self.ctx)

        assert ast.stmts[0].area.area == [Cell(4, 4), Rows(), Columns(), Boxes(2, 2)]

    def test_flattens_multiple_levels(self):
        ast = make_ast(
            Region(
                [
                    Row(1),
                    Region(
                        [
                            Column(2),
                            Region([Box(3), Cell(5, 5)]),
                            Boxes(3, 3),
                        ]
                    ),
                    Columns(),
                ]
            )
        )

        ast = AreaFlatteningPass().run(ast, self.ctx)

        assert ast.stmts[0].area.area == [
            Row(1),
            Column(2),
            Box(3),
            Cell(5, 5),
            Boxes(3, 3),
            Columns(),
        ]
