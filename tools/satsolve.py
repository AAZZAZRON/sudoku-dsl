"""A stand-in for the `cadical` binary, which has no Windows build.

Reads a DIMACS CNF file, runs CaDiCaL 1.9.5 (vendored inside PySAT as a C
extension), and prints competition-format output on stdout:

    c conflicts 1183
    c decisions 4291
    s SATISFIABLE
    v 1 -2 -3 ... 0

Exit code is 10 for SAT, 20 for UNSAT -- the same convention the real binary
uses, so a caller cannot tell the difference. If a native `cadical` ever shows
up on PATH, point tools/dimacs.SOLVER_CMD at it and delete this file.

    python tools/satsolve.py puzzle.cnf
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pysat.solvers import Cadical195  # noqa: E402

from dimacs import EXIT_SAT, EXIT_UNSAT, read_dimacs  # noqa: E402

# The stats CaDiCaL tracks that are worth reporting. Conflicts is the one that
# matters for comparing encodings: it is deterministic, unlike wall-clock.
REPORTED_STATS = ("conflicts", "decisions", "propagations", "restarts")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Solve a DIMACS CNF file with CaDiCaL.")
    ap.add_argument("cnf", type=Path, help="DIMACS CNF file")
    ap.add_argument("-q", "--quiet", action="store_true", help="suppress c lines")
    ap.add_argument("--no-model", action="store_true", help="suppress v lines")
    args = ap.parse_args(argv)

    n_vars, clauses = read_dimacs(args.cnf)

    with Cadical195(bootstrap_with=clauses) as solver:
        sat = bool(solver.solve())
        model: list[int] = (solver.get_model() or []) if sat else []
        stats: dict[str, int] = solver.accum_stats() or {}

    out = sys.stdout
    if not args.quiet:
        for key in REPORTED_STATS:
            if key in stats:
                out.write(f"c {key} {stats[key]}\n")

    if not sat:
        out.write("s UNSATISFIABLE\n")
        return EXIT_UNSAT

    out.write("s SATISFIABLE\n")
    if not args.no_model:
        # A variable declared in the header but absent from every clause is
        # unconstrained; the real solver still prints a polarity for it.
        assignment = {abs(lit): lit for lit in model}
        literals = [assignment.get(v, -v) for v in range(1, max(n_vars, len(model)) + 1)]
        for i in range(0, len(literals), 20):  # wrap, like cadical does
            out.write("v " + " ".join(str(lit) for lit in literals[i:i + 20]) + "\n")
        out.write("v 0\n")
    return EXIT_SAT


if __name__ == "__main__":
    raise SystemExit(main())
