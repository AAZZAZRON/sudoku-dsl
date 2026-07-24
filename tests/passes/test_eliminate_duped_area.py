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
from src.compiler_pass.eliminate_duped_area import EliminateDupedAreaPass
from tests.helpers import DSLTestCase


def make_ast(areas):
    return AST([UniquenessStmt(Region(areas))])


def assert_same_areas(actual, expected):
    # Order doesn't matter for a uniqueness constraint, so compare as multisets
    # via a stable canonical ordering instead of asserting exact list order.
    assert sorted(actual, key=repr) == sorted(expected, key=repr)


class TestEliminateDupedArea(DSLTestCase):
    def test_no_dupes_is_a_no_op(self):
        areas = [Cell(1, 1), Row(2), Column(3), Rows(), Columns(), Box(4), Boxes(2, 2)]
        ast = make_ast(list(areas))

        ast = EliminateDupedAreaPass().run(ast, self.ctx)

        assert_same_areas(ast.stmts[0].area.area, areas)

    def test_dedupes_once(self):
        ast = make_ast([Cell(1, 1), Cell(1, 1), Row(2), Column(3)])

        ast = EliminateDupedAreaPass().run(ast, self.ctx)

        assert_same_areas(ast.stmts[0].area.area, [Cell(1, 1), Row(2), Column(3)])

    def test_dedupes_multiple(self):
        ast = make_ast(
            [
                Cell(1, 1),
                Cell(1, 1),
                Row(1),
                Row(1),
                Column(2),
                Column(2),
                Box(3),
                Boxes(2, 2),
                Boxes(2, 2),
            ]
        )

        ast = EliminateDupedAreaPass().run(ast, self.ctx)

        assert_same_areas(
            ast.stmts[0].area.area,
            [Cell(1, 1), Row(1), Column(2), Box(3), Boxes(2, 2)],
        )

    def test_equal_but_distinct_instances_dedupe(self):
        # Row(1) and Row(1) are separate objects but must be treated as duplicates
        # via structural (dataclass) equality, not identity.
        a, b = Row(1), Row(1)
        assert a is not b
        assert a == b

        ast = make_ast([a, b])

        ast = EliminateDupedAreaPass().run(ast, self.ctx)

        assert ast.stmts[0].area.area == [Row(1)]
