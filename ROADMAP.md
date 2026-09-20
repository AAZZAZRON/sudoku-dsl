# Roadmap: thermo end to end

Goal: `puzzle.sud` containing a thermometer constraint compiles to DIMACS, gets
solved, and prints a grid. Everything else is deferred.

The ordering principle: **build the backend first against hand-constructed IR,
then meet it with the frontend.** The encoding and the surface syntax are two
independent hard problems, and debugging them simultaneously means never
knowing which one is lying.

---

## Where you are

| have | missing |
| --- | --- |
| lexer with spans, parser, caret diagnostics | variable allocation |
| name resolution with bindings | IR of any kind |
| `tools/dimacs.py` — write, read, solve, parse output | expansion / lowering |
| `tests/test_classic_sudoku.py` — hardcoded reference encoder | DFA encoding |
| grammar: `unique region {...};`, `given r1c1 = 5;` | thermo syntax |

`tests/test_classic_sudoku.py` is the phase-0 oracle. Every milestone below that
touches classic sudoku is checked against it.

---

## M0 — variable allocation

The boundary between "sudoku" and "boolean". One object that hands out
propositional variable indices and can map them back.

- `(row, col, value) -> int` and `int -> (row, col, value)`
- fresh/auxiliary variables from the **same** counter, so nothing collides
- a side map from every auxiliary variable to a human-readable description of
  what it means

**Done when:** allocation round-trips, and re-deriving the classic-sudoku clause
set through the allocator produces the same clause multiset as
`encode_sudoku()` in the oracle.

**Why the description map:** the first time the solver says UNSAT and you don't
know why, that map is all that stands between you and reading raw integers.
Free to add now, miserable to retrofit.

---

## M1 — the IR, without a frontend

A flat `list[Assertion]`. Start with the minimum that expresses classic sudoku —
likely a direct clause form and an at-most-one form. Resist adding boolean
connectives until a constraint actually needs nesting.

Then one lowering function: `list[Assertion] -> list[Clause]`.

**Done when:** you can hand-build classic sudoku *in the IR* in a Python script,
lower it, solve it, and get the same solution as the oracle on the same puzzle.

No parser involvement at all. If this step is awkward, the IR is wrong, and
finding that out now costs nothing.

**Decision:** does at-most-one stay an IR node, or get expanded to pairwise
clauses during construction? Keeping it as a node is what makes encoding
selection a later pass rather than an impossibility.

---

## M2 — the DFA node and its encoding

The milestone with real content. A DFA node over an ordered cell sequence:
states, transitions, accept set.

**Encode it, then verify by brute force.** For a 3-cell thermo there are 9³ =
729 assignments. Enumerate all of them in Python, decide accept/reject directly
from the DFA definition, and separately ask the solver whether each assignment
is consistent with the encoding. Every disagreement is a bug in the encoding.

That exhaustive check is the whole point of this milestone. Eyeballing a
satisfying assignment proves almost nothing — an encoding that is too *weak*
(admits assignments it should reject) still produces plausible-looking output.

**Decisions to make here:**

- forward implication only, or biconditional? Forward-only is cheaper but makes
  the node assertible-only — it cannot appear under a negation or inside a
  disjunction. If that is the choice, the IR is a list of assertions, not an
  expression tree, and that should be true in the types.
- what a state is, and how transition clauses are shaped
- how the accept condition is asserted at the end of the chain

**Done when:** a hand-built thermo DFA over 3 cells agrees with brute-force
enumeration on all 729 assignments, and over 4 cells on all 6561.

---

## M3 — expansion for what already parses

First frontend work. `AST -> list[Assertion]` for the two statement forms that
exist today: `unique region {...}` and `given r1c1 = 5`.

Structure it as a compile-time interpreter: `env` maps names to compile-time
values, emission is a side effect. Keep two levels of value strictly separate —
compile-time things (cells, integers, regions) versus output variables
(propositional booleans that the pass only ever names, never evaluates).

**Done when:** a `.sud` file containing 9 rows + 9 columns + 9 boxes of
`unique region {...}` plus a puzzle's worth of `given` statements compiles,
solves, and matches the oracle's solution for the same puzzle.

That is classic sudoku expressed entirely in your language, with no special
casing of rows/columns/boxes — one of the two "is the primitive set done" tests
from the spec.

---

## M4 — thermo syntax

Now the surface syntax has a known target: whatever M2's node needs. Design
backward from that.

Minimum viable: enough to express one thermometer. Not the general DFA
authoring syntax from the notes — that can come later, and designing it now
means designing against a node you have not finished validating.

**This is where scoping arrives.** The change identified earlier:

- `Scope` = dict + parent pointer, `lookup` walks the chain
- `Use` gains a `scope` field, captured when the symbol is walked
- the traversal pushes a frame on entry, restores the parent on exit
- `declare` checks only the current frame; shadowing across frames becomes a
  policy decision rather than automatically an error
- builtins become the root scope

Downstream is unaffected — consumers hold `Binding` objects, not names.

**Done when:** a thermo written in source produces the same IR as the
hand-built node from M2. Compare the IR, not the CNF — clause order and
auxiliary numbering will differ and do not matter.

---

## M5 — the commands

```
python -m src.main compile puzzle.sud -o out.cnf
python -m src.main solve   puzzle.sud
```

`solve` runs the pipeline, calls the solver via `tools/dimacs.py`, decodes the
model through M0's map, and prints a grid. Diagnostics already render with
carets; keep the exit codes (0 ok, 1 compile error, 2 bad invocation).

**Done when:** a thermo puzzle goes from source to printed grid in one command.

---

## M6 — differential testing

The oracle earns its keep. For a corpus of puzzles: encode via the compiler,
encode via `tests/test_classic_sudoku.py`, solve both, assert the same
satisfiability and the same solution.

Add the uniqueness check while you are here — solve, add a blocking clause
negating the model, solve again, assert UNSAT. That catches encodings that are
too weak in a way single-solve testing never will.

---

## Explicitly not in v0

- encoding selection (one encoding per atom; the *pass* exists, with one branch)
- boolean connectives, NNF, Tseitin — add them when a constraint needs nesting
- general DFA authoring syntax
- any variant beyond classic + thermo
- benchmarking

---

## Order of attack

M0 → M1 → M2 are pure backend and need no frontend changes at all. If motivation
is the constraint, that is also the stretch with the most visible payoff per
hour: by the end of M2 you have a verified DFA encoder, which is the piece the
whole project is actually about.

M3 is the first place the two halves touch, and it is deliberately scoped to
constructs that already parse, so nothing about the frontend has to change.

M4 is the only milestone that requires new language design. It is last on
purpose.
