"""Checks the solver plumbing works. Says nothing about sudoku."""

import pytest

from dimacs import parse_solver_output, read_dimacs, solve_clauses, write_dimacs


def test_write_then_read_roundtrips(tmp_path):
    clauses = [[1, -2, 3], [-1, 2], [3]]
    path = write_dimacs(clauses, tmp_path / "f.cnf", comments=["hello"])

    assert "p cnf 3 3" in path.read_text()
    assert read_dimacs(path) == (3, clauses)


def test_header_declares_unused_variables(tmp_path):
    path = write_dimacs([[1]], tmp_path / "f.cnf", n_vars=9)
    assert read_dimacs(path)[0] == 9


def test_parse_solver_output_reads_stats_and_model():
    result = parse_solver_output("c conflicts 42\ns SATISFIABLE\nv 1 -2\nv 3 0\n")

    assert result.sat
    assert result.model == [1, -2, 3]
    assert result.stats["conflicts"] == 42
    assert result.value(1) and not result.value(2)


def test_solves_a_satisfiable_formula(tmp_path):
    # (x1) & (~x1 | x2) forces both true.
    result = solve_clauses([[1], [-1, 2]], tmp_path / "sat.cnf")

    assert result.sat
    assert result.true_vars() == [1, 2]


def test_reports_unsat(tmp_path):
    result = solve_clauses([[1], [-1]], tmp_path / "unsat.cnf")

    assert result.status == "UNSAT"
    assert result.model == []


def test_model_covers_every_declared_variable(tmp_path):
    # Variable 5 appears in no clause but is declared, so it still gets a value.
    result = solve_clauses([[1]], tmp_path / "gap.cnf", n_vars=5)

    assert len(result.model) == 5


@pytest.mark.parametrize("n", [5, 7])
def test_pigeonhole_is_unsat(tmp_path, n):
    # n+1 pigeons into n holes. Kept small: PHP is exponentially hard for
    # resolution, so n=10 already takes minutes.
    var = lambda p, h: p * n + h + 1  # noqa: E731
    clauses = [[var(p, h) for h in range(n)] for p in range(n + 1)]
    clauses += [[-var(p, h), -var(q, h)]
                for h in range(n) for p in range(n + 1) for q in range(p + 1, n + 1)]

    result = solve_clauses(clauses, tmp_path / "php.cnf")
    assert result.status == "UNSAT"
