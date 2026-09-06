# Sudoku Rules Compiler: Project Spec

## Concept

A compiler for a small language that describes **sudoku variant rulesets**, lowering them
through several IR levels down to **DIMACS CNF**, which an external SAT solver then solves.

This is not a sudoku solver. The solver is a black box (CaDiCaL). The project is the
compiler: the language, the IR levels, and the passes between them.

```
rules.sud    (a program: user definitions, quantifiers, regions, constraints)
puzzle.txt   (data: the givens for one puzzle)
      |
      v   [ this project ]
puzzle.cnf   (DIMACS)
      |
      v   [ external: cadical ]
model        (truth assignment)
      |
      v   [ this project: decoder ]
solved grid
```

### What already exists vs what gets built

| Built here | Already exists |
| --- | --- |
| the rules language + parser | DIMACS CNF format (just a text convention) |
| IR levels and passes | the SAT solver (CaDiCaL / Kissat / MiniSat) |
| the CNF encoding | |
| the DIMACS printer | |
| the model decoder | |

### Why this is a real compiler and not a translator

The source language has definitions, quantifiers, ordered regions, and arithmetic.
The target has booleans and clauses. Nothing else. Everything structural is destroyed on
the way down, and there are many *correct* ways to destroy it with wildly different solver
performance. That choice is what makes the middle passes interesting.

## Scope constraints

- **Grid is fixed at 9x9 with values 1-9.** Not parametric. No 16x16, no 4x4.
- Everything else about the rules is open.

Target variant list (this is effectively the language's spec; every primitive added should
be justified by two or more of these):

classic, killer cages, thermometers, arrows, sandwich, german whispers, anti-knight,
anti-king, non-consecutive, diagonal (X-sudoku), windoku, miracle sudoku

## Architecture

```
puzzle language        user definitions, quantifiers, geometry patterns
      |  expansion pass: inline definitions, unroll quantifiers, resolve geometry
constraint layer       concrete relations over concrete cell indices
      |  encoding selection pass
CNF layer              clauses + auxiliary variables
      |  (optional) preprocessing: subsumption, unit propagation, BVE
DIMACS text            dumb printer, zero logic
```

**Hard rule: the final IR-to-DIMACS step is a printer with no logic in it.** All encoding
decisions happen in a pass above the CNF layer, even when there is only one choice
available. If encoding logic leaks into the printer, every later pass has to fight it.

## Background: the CNF target

CNF is an AND of ORs. A literal is a variable or its negation; a clause is an OR of
literals; the formula is an AND of clauses. That is the whole grammar.

DIMACS serializes it: variables are positive integers, negation is a minus sign, each
clause is a line ending in 0.

```
p cnf 4 3
1 -2 0
-1 3 0
2 -3 4 0
```

### Baseline encoding for classic 9x9

Variables: `x[r][c][v]` means "cell (r,c) holds value v". 729 variables, mapped
bijectively onto 1..729.

Clauses needed:
- each cell has **at least one** value: one 9-literal clause per cell
- each cell has **at most one** value: at-most-one over the 9 value-literals
- each value appears at most once per row / column / box: at-most-one over the 9 cells
- givens: unit clauses

Note the first two encode facts the grid representation gave for free. They are the cost of
the representation, not sudoku rules.

Note also that at-most-one appears in four different roles over different literal sets.
That symmetry is what the constraint layer should capture as a single op.

### At-most-one encodings (the cost model, for later)

| encoding | clauses | aux vars | propagation |
| --- | --- | --- | --- |
| pairwise | n(n-1)/2 | 0 | arc-consistent |
| sequential (Sinz ladder) | ~3n | n-1 | arc-consistent |
| commander | ~3n | ~n/2 | arc-consistent |
| binary | n log n | log n | weaker |

At n=9 pairwise is 36 clauses and simply wins. Hardcode it initially. The contested cases
show up with killer cages and cardinality constraints.

**Smaller is not reliably faster.** The binary encoding is smallest past n≈10 and usually
solves slower, because unit propagation cannot derive as much through the auxiliary bits.
Redundant clauses (e.g. "every value appears at least once per row", which is implied by
pigeonhole) often make solvers faster despite adding size. Any claim about which encoding
is better must be backed by measurement, not clause counts.

## Open design decisions

These are the author's to make. **Do not silently decide them; surface the tradeoff and
ask.**

1. **Ordered vs unordered regions.** Thermos and arrows need order; all-different does not.
   One type where some relations ignore order, or two types?
2. **Do users write relations or only compose them?** Can `increasing` be defined from
   something smaller, or is it a builtin? Pushing everything down to arithmetic
   comparisons makes the primitive set small and the expansion pass deep.
3. **How is geometry expressed?** Killer cages are per-puzzle data. Anti-knight is a
   pattern quantified over all positions. Are these the same mechanism (offset lists plus
   quantification, unrolled at compile time) or different ones?
4. **Where does the ruleset end and the puzzle instance begin?** Separate files? Separate
   compilation, with the ruleset compiled once and the givens bolted on?
5. **How do the givens enter?** Unit clauses (simple, one compile per puzzle) or
   compile-time constants that get propagated (most of the formula may collapse)?
6. **Who allocates auxiliary variables?** Ladder encodings, totalizers, and channelling all
   introduce fresh variables. Symbol table, SSA values, or a counter threaded through
   lowering? Annoying to change once patterns depend on it.

### Design tests

- Can Miracle Sudoku (anti-knight + anti-king + orthogonally-adjacent non-consecutive) be
  written with no new builtins?
- Can **classic sudoku itself** be expressed using only the primitives, with rows, columns,
  and boxes not special-cased?

If either fails, the primitive set is not done.

## Plan

Phases are roughly a weekend each. Phases 0-6 are the critical path; everything after is
optional improvement on a working system.

### Phase 0: prove the target (throwaway)
Pure Python, no compiler. Hardcode classic 9x9, emit the 729 variables and clause set,
write DIMACS, shell out to `cadical`, decode the `v` lines back into a grid.

Kept afterward as the **reference implementation** for differential testing.

*Milestone:* solves a known puzzle correctly.

### Phase 1: language design (paper, no code)
Settle the open decisions above. Hand-write five variants in the candidate grammar.

*Milestone:* grammar sketch plus five variants expressed in it.

### Phases 2-3: frontend
Parser, AST, name resolution for user definitions. Decent error messages.

*Milestone:* parses a ruleset, reports a useful error on a typo.

### Phases 4-5: expansion pass (the core of the project)
Inline user definitions, unroll quantifiers, resolve geometry into concrete cell indices.
Output is the flat constraint layer.

*Milestone:* the classic ruleset expands into exactly the constraint set the Phase 0
reference produced. Engineer for this comparison; it is a free correctness check.

### Phase 6: constraint layer to CNF, one encoding
Pairwise at-most-one everywhere. Dumb DIMACS printer.

*Milestone:* **end to end.** `rules.sud` + `puzzle.txt` -> cadical -> solved grid.

### Phase 7: benchmark harness
Puzzle corpus across variants and difficulties. Runner that compiles each under every
encoding option and measures. Primary metric: **conflict count** (stable). Secondary:
wall-clock (noisy). Run with the solver's own preprocessing both on and off, since it may
rewrite away an encoding difference entirely.

Also add the uniqueness check: solve, add the negation of the model as a blocking clause,
re-solve. UNSAT means unique; SAT hands back a second solution. Four lines, highest
user-visible value per unit of effort in the project.

*Milestone:* a table of numbers.

### Phase 8+: optional menu, each independently droppable
- cage combination enumeration (a 3-cell cage summing to 7 admits only {1,2,4}, so most of
  the constraint collapses into unit clauses at compile time)
- a second at-most-one encoding plus a selection heuristic, with the threshold justified by
  Phase 7 data
- compile-time propagation of givens (naked singles, hidden singles); easy puzzles may
  solve entirely at compile time
- unsat core mapped back through every lowering level to source constructs, so an
  unsatisfiable puzzle reports "cage C conflicts with the thermo on row 4" instead of
  "UNSAT". Requires carrying provenance through all passes.
- CNF preprocessing passes (subsumption, pure literal elimination, bounded variable
  elimination)

## Non-goals

- **Not MLIR, for now.** Build in whatever language is fastest to iterate in. If the IR
  levels prove useful, port to MLIR afterward as a separate exercise with this as a working
  reference. Doing both at once means debugging the compiler and TableGen simultaneously.
- **Not writing a SAT solver.** Shell out to CaDiCaL.
- **Not parametric grid sizes.**
- **Not beating existing sudoku solvers.** The point is the compiler.

## Testing

- **Differential against Phase 0** for classic sudoku, at the constraint layer and at CNF.
- **Correctness oracle:** any model returned by the solver gets checked against the ruleset
  semantics directly. If the compiler is wrong, this catches it immediately.
- **Snapshot tests** on IR at every level boundary.
- **Negative tests:** unsatisfiable puzzles, puzzles with multiple solutions, puzzles with
  very few givens. Proving UNSAT is generally much harder than finding a solution, so these
  are also the interesting benchmark cases.

## Working notes for the assistant

- The author is doing this to learn compiler construction. Prefer targeted hints and
  design questions over finished implementations, especially for the expansion pass and
  the language design, which are the parts worth struggling with.
- Clean implementations are welcome for standard, uninteresting primitives (DIMACS
  serialization, solver output parsing, CLI plumbing, test harness).
- The open design decisions above belong to the author. Raise the tradeoff and ask rather
  than picking one.
