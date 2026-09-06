"""DIMACS serialization, solver invocation, and solver-output parsing.

Plumbing only. Nothing in here knows what a sudoku is.

The solver is treated as a black box behind a text interface: write a .cnf file,
run a command on it, read `s`/`v` lines off stdout. That is the same interface a
real `cadical` binary presents, so `SOLVER_CMD` can be swapped for one later
without touching anything else.
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

Clause = Sequence[int]

# The command to invoke, with the .cnf path appended. Points at the bundled
# shim by default; replace with e.g. ["cadical"] or ["wsl", "cadical"] to use a
# real binary, whose output this module already understands.
SOLVER_CMD: list[str] = [sys.executable, str(Path(__file__).with_name("satsolve.py"))]

# Competition exit-code convention, which CaDiCaL and the shim both follow.
EXIT_SAT = 10
EXIT_UNSAT = 20


def write_dimacs(clauses: Iterable[Clause], path: str | Path, n_vars: int | None = None,
                 comments: Iterable[str] = ()) -> Path:
    """Write clauses to `path` in DIMACS CNF. No logic, just serialization.

    `n_vars` defaults to the largest variable mentioned, but pass it explicitly
    when the variable space is known up front -- a variable that appears in no
    clause is still a variable, and the header is what tells the solver that.
    """
    clauses = [list(c) for c in clauses]
    if n_vars is None:
        n_vars = max((abs(lit) for c in clauses for lit in c), default=0)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="\n") as f:
        for line in comments:
            f.write(f"c {line}\n")
        f.write(f"p cnf {n_vars} {len(clauses)}\n")
        for clause in clauses:
            f.write(" ".join(str(lit) for lit in clause) + " 0\n")
    return path


def read_dimacs(path: str | Path) -> tuple[int, list[list[int]]]:
    """Read a DIMACS CNF file. Returns (n_vars from the header, clauses)."""
    n_vars = 0
    clauses: list[list[int]] = []
    current: list[int] = []

    # utf-8-sig so a stray BOM (anything written by PowerShell's Out-File) does
    # not glue itself to the first token.
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line[0] == "c":
            continue
        if line[0] == "p":
            n_vars = int(line.split()[2])
            continue
        if line[0] == "%":  # SATLIB files end with a "%\n0" trailer
            break
        for tok in line.split():
            lit = int(tok)
            if lit == 0:
                clauses.append(current)
                current = []
            else:
                current.append(lit)

    if current:
        clauses.append(current)
    return n_vars, clauses


@dataclass
class Result:
    """What came back from the solver."""

    status: str  # "SAT" | "UNSAT" | "UNKNOWN"
    model: list[int] = field(default_factory=list)  # signed literals, one per variable
    stats: dict[str, int] = field(default_factory=dict)  # from `c key value` lines

    @property
    def sat(self) -> bool:
        return self.status == "SAT"

    def value(self, var: int) -> bool:
        """True iff variable `var` is true in the model."""
        return self.model[var - 1] > 0

    def true_vars(self) -> list[int]:
        return [lit for lit in self.model if lit > 0]


def parse_solver_output(text: str) -> Result:
    """Parse competition-format solver output (`s` line, `v` lines, `c` comments)."""
    status = "UNKNOWN"
    model: list[int] = []
    stats: dict[str, int] = {}

    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        tag, rest = parts[0], parts[1:]
        if tag == "s" and rest:
            status = {"SATISFIABLE": "SAT", "UNSATISFIABLE": "UNSAT"}.get(rest[0], "UNKNOWN")
        elif tag == "v":
            model.extend(int(tok) for tok in rest if tok != "0")
        elif tag == "c" and len(rest) == 2:
            try:
                stats[rest[0]] = int(rest[1])
            except ValueError:
                pass

    return Result(status=status, model=model, stats=stats)


def solve(cnf_path: str | Path, solver_cmd: Sequence[str] | None = None,
          timeout: float | None = None) -> Result:
    """Run the solver on a .cnf file and parse what it says."""
    cmd = [*(solver_cmd or SOLVER_CMD), str(cnf_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

    if proc.returncode not in (EXIT_SAT, EXIT_UNSAT, 0):
        raise RuntimeError(
            f"solver {cmd[0]!r} exited {proc.returncode}\n{proc.stderr or proc.stdout}"
        )
    return parse_solver_output(proc.stdout)


def solve_clauses(clauses: Iterable[Clause], cnf_path: str | Path,
                  n_vars: int | None = None, **kwargs) -> Result:
    """write_dimacs + solve. The .cnf file is kept around so it can be inspected."""
    write_dimacs(clauses, cnf_path, n_vars)
    return solve(cnf_path, **kwargs)
