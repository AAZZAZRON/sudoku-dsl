# Encoding Notes

Working notes on how constraints become CNF, from the Phase 1 design discussion.
Companion to `sudoku-compiler-spec.md`, which holds the plan and the open decisions.

---

## 0. The one idea

**There is no arithmetic to convert.**

A cell does not hold a number. It holds nine booleans. The `+` in `sum(cage) == 20`
exists only inside the compiler, at compile time, as ordinary integer addition that
decides *which combinations of booleans to permit*. The SAT solver never adds anything;
it sees signed integers and zeros.

Every encoding technique below is a different way of organizing that compile-time
evaluation. None of them "translate arithmetic into logic," because the arithmetic was
never in the formula.

---

## 1. Compile-time vs solve-time

The split that organizes the whole language.

| compile-time (the compiler knows) | solve-time (the solver decides) |
| --- | --- |
| cell coordinates | the value in a cell |
| region membership | which cells satisfy a property |
| loop bounds, quantifier ranges | anything derived from cell values |
| integer literals (`ct` in a killer cage) | |

Consequences:

- **Every operator is potentially two operators.** `a + b` on compile-time ints is
  evaluated and gone. On cell values it is a constraint that must be encoded.
- **Loops that range only over compile-time things unroll completely.** No program can
  fail to terminate, and the CNF is always finite. Worth preserving deliberately.
- `forall` over constraints = emit them all. `exists` over constraints = a disjunction,
  which needs Tseitin. Not symmetric.
- A "pointer deref" distinction (`c` = a location, `*c` = a solve-time digit) makes this
  visible in the source. Without it, `region[0] < region[1]` is ambiguous between
  comparing coordinates and comparing digits.

---

## 2. The narrow waist

You do not need a CNF lowering that understands rules. You need a **small closed set of
relation shapes** that all ground constraints reduce to.

```
source language     open-ended, user definitions, quantifiers
      |  expansion: inline, unroll, resolve geometry
constraint layer    <-- THE WAIST: finite instruction set, everything ground
      |  encoder library, one per shape, plus universal fallbacks
CNF
```

After expansion everything is **ground**: no names, no quantifiers, concrete cell indices.
The only open question is which atoms remain. Users get an infinite language; the encoder
gets a finite instruction set. Same trick as LLVM IR.

**The Phase 1 exercise:** go through all twelve target variants and write down, for each,
the *shape* of the relation after expansion — not the sudoku meaning. anti-knight,
anti-king, and non-consecutive are all "binary relation on a pair, given as a table," i.e.
one instruction with three different tables. The twelve probably collapse to about four
shapes. Design the waist first; let it drive the syntax.

---

## 3. Encoding a relation: tables (extensional encoding)

A relation over k cells is a set of allowed tuples. Written **intensionally** it is a
formula (`|a-b| != 1`); written **extensionally** it is the literal list. The table.

The compiler produces the table by **evaluating the user's macro body on all 9^k tuples
using ordinary integer arithmetic**. The rule's meaning is consumed entirely in the
expansion pass. What reaches the CNF layer is a uniform data structure, so one encoder
handles every rule anyone will ever write at that arity — including ones never seen before.

### Two dual encodings

**Conflict clauses** — forbid each bad tuple:
```
(¬x[c1][v1] ∨ ¬x[c2][v2] ∨ ... ∨ ¬x[ck][vk])       one per FORBIDDEN tuple
```
Size = number of forbidden tuples. Works at any arity. Non-consecutive = 16 binary clauses.

Note: pairwise at-most-one *is* the conflict-clause table for `≠`. Phase 0 was already
emitting tables without calling them that.

**Support clauses** — for each cell value, require a compatible partner:
```
(¬x[a][v] ∨ x[b][w1] ∨ x[b][w2] ∨ ...)             one per (cell, value)
```
For k=2 this is **18 clauses regardless of the relation**, and it is arc-consistent. If a
value has no compatible partner the clause degenerates to a unit clause — the encoder
deletes impossible values for free. Does not generalize past k=2 without aux variables.

Pick whichever is smaller: conflict clauses when few tuples are forbidden, supports when
few are allowed.

### The wall

```
k=2       81 tuples     trivial
k=3      729            fine
k=4    6,561            fine -- quad lives here
k=5   59,049            survivable
k=6  531,441            no
k=9  387,420,489        absolutely not
```

Tables are the **small-arity universal fallback**. Escapes past the wall: decompose into
binary chains (thermo = four `<`), or introduce aux variables (§4).

### Free bonus

The table *is* the definition of the constraint. Any clever encoding can be verified
against it by brute force — enumerate all 9^k tuples, check the encoding accepts exactly
the allowed ones. Not a spot check, an exhaustive correctness proof at that arity. Write
the table encoder first even though it is the slow one.

---

## 4. Encoding structure: the DFA unroll

**The big one.** Handles killer, arrow, thermo, whispers, non-consecutive, sandwich — all
with one mechanism.

### The mental flip

Do not figure out which cells are in the sandwich. Build a **machine** that works no matter
where the sandwich is, and let the solver pick the path through it. The aux variables *are*
the machine's states; the solver assigns them alongside the cell values, so it effectively
chooses "where the sandwich is" as part of solving.

### Why it is finite

You are not encoding a DFA (unbounded input, impossible in finite CNF). You are encoding
**"this DFA accepts this specific length-n input,"** with n known at compile time. Fixed
length × finite alphabet × finite states = finite clause set. Bounded model checking.

The spec's "9×9, not parametric" constraint is what buys this.

### The recipe

1. **Pick a scan order** over the cells.
2. **Ask what you must remember**: *if I stopped here and someone told me only the state,
   could I finish the job?* That is the state space. **This is the only creative step.**
3. **Write the transition as a plain function**, `(state, value) -> state`. Ordinary
   compile-time code. All rule logic lives here. Unit-testable on its own.
4. **Unroll.** One variable layer per cell, one clause per (state, value).

### The clause template

`s[i][q]` = "after scanning i cells, the machine is in state q" (one-hot over states).

```
base      (s[0][q0])                        and  (¬s[0][q]) for every other q
transition (¬s[i+1][q'] ∨ ¬x[c_i+1][v] ∨ s[i][q])     for every i, q', v
                                                       where q --v--> q'
           (¬s[i+1][q'] ∨ ¬x[c_i+1][v])                if no q leads to q' on v
accept    (s[n][q_accept])
```

Backward direction only — the forward direction alone is unsound (all-states-true
satisfies it). Backward needs no at-most-one on the state layers, which is a polarity
saving worth taking.

Cost: `cells × states × 9` ternary clauses.

### State spaces

```
constraint            state                        #states
-----------------------------------------------------------
thermo / whispers     previous cell's value        9
non-consecutive line  previous cell's value        9
killer sum / arrow    running total                46
sandwich              (phase, running total)       ~73
alldiff               set of values used so far    512   <- use AMO instead
```

The state space is the entire cost model. Small state = free. Blowup = the signal that the
constraint wants a specialized encoder. A measurable criterion, not a judgment call.

### Worked: killer cage, 9 cells, sum 20

`s[i][t]` = "the first i cells sum to t", i in 0..9, t in 0..45. ~460 aux vars.

```
(s[0][0])                                     nothing sums to nonzero
(¬s[0][t])            for t != 0
(¬s[i+1][t] ∨ ¬x[c][v] ∨ s[i][t−v])           t−v in range
(¬s[i+1][t] ∨ ¬x[c][v])                       t−v out of range
(s[9][20])
```

~3,700 ternary clauses, versus 387,420,489 table rows. The `t−v` is an **array subscript
computed by the compiler while emitting the clause**. That is where the arithmetic went.

Cages also need alldiff — separate constraint, nine AMOs.

### Worked: sandwich

Rule: sum the digits strictly between the 1 and the 9 in a line. The unknown is *where the
crusts are*, so put it in the state.

```
state = (phase, total),  phase in {before, inside, after}

before, t  +  v in {1,9}  ->  inside, 0        crust found, start counting
before, t  +  otherwise   ->  before, 0        not there yet
inside, t  +  v in {1,9}  ->  after,  t        other crust, stop
inside, t  +  otherwise   ->  inside, t+v      in the filling, accumulate
after,  t  +  anything    ->  after,  t        done

accept: phase = after and total = k
```

The `inside` row is the "which cells do I sum" question answered **locally** — not "which
cells are between the crusts" but "am I currently between them," which the state knows.

---

## 5. Boolean structure: Tseitin

Needed when a constraint stops being *asserted* and starts being **used as a value**:
kropki as "consecutive OR ratio-2", `if/then`, negating a constraint, reification.

Most constraints never touch it — a top-level AND is just "put all the clauses in the pile."

### Why not just distribute

`(a1∧b1) ∨ ... ∨ (an∧bn)` distributes to **2ⁿ** clauses. Tseitin refuses to distribute:
give every subformula a fresh variable, assert `t ↔ <node>` (local, fixed size), assert the
root. Linear in formula size. Equisatisfiable, not equivalent — models restrict correctly,
and the aux vars get discarded at decode time.

### Gate clauses

```
t ↔ (a ∧ b)     (¬t ∨ a)  (¬t ∨ b)  (t ∨ ¬a ∨ ¬b)
t ↔ (a ∨ b)     (¬t ∨ a ∨ b)  (t ∨ ¬a)  (t ∨ ¬b)
t ↔ ¬a          allocate nothing -- return the negated literal
t ↔ (a ⊕ b)     (¬t ∨ a ∨ b) (¬t ∨ ¬a ∨ ¬b) (t ∨ ¬a ∨ b) (t ∨ a ∨ ¬b)

t ↔ (a1 ∧ ... ∧ an)    (¬t ∨ ai) each i,  plus  (t ∨ ¬a1 ∨ ... ∨ ¬an)
t ↔ (a1 ∨ ... ∨ an)    (¬t ∨ a1 ∨ ... ∨ an),  plus  (t ∨ ¬ai) each i
```

NOT being free means you can push negations to the leaves and drop NOT nodes from the IR.

### The algorithm

```
tseitin(node) -> literal:
    if leaf: return its literal
    kids = [tseitin(c) for c in node.children]
    t = fresh_var()
    emit(gate_clauses(node.op, t, kids))
    return t

emit([tseitin(root)])      # unit clause asserting the root
```

Post-order walk returning an int. This is exactly generating temporaries for three-address
code; gate clauses are the instruction encoding; `fresh_var()` is open decision #6, a
counter starting at 730.

**Two cheap upgrades:** hash-cons nodes so identical subformulas share a variable (the tree
is really a DAG — expansion emits the same shapes constantly). And polarity: a subformula
occurring only positively needs `t → sub`, not `↔`, halving gate clauses
(Plaisted–Greenbaum). Do not do this to anything you plan to count models over.

### Do not "just Tseitin everything"

It is more work, not less. Tseitin needs a *circuit*; for `sum(cage) == 20` the circuit is
a binary adder, requiring bit-blasting cell values into bits, requiring channelling to a
binary encoding, which propagates badly. More code, slower solver. The DP route is less
work. Tseitin for boolean structure only.

---

## 6. Encoder dispatch = instruction selection

```
     compiler backend                  this compiler
  ------------------------      ----------------------------
  expression tree                expanded constraint body
  target instruction set         encoder library
  tile with cheapest cover       pick best matching encoder
  fall back to generic seq       fall back to table / Tseitin
```

The compiler never understands the rule. It pattern-matches the ground body against known
shapes, most specific first:

```
1. alldiff(cells)?                -> AMO family
2. sum(cells) ⋈ const?            -> DFA / totalizer
3. chain of binary relations?     -> N binary tables    (thermo, whispers)
4. arity <= K?                    -> enumerate 9^k, conflict clauses
5. circuit-expressible?           -> Tseitin
6. otherwise                      -> compile error
```

4 and 5 are the safety net. 1–3 are optimizations added one at a time with Phase 7 numbers.

**Step 6 is legitimate.** A compiler may reject programs. "Cannot encode this, decompose it
or use a builtin" is a fine diagnostic. You do not owe the user a universal encoder.

**Normalization goes in front.** `sum(r) == k`, `k == sum(r)`, and `sum(r) - k == 0` are the
same constraint; canonicalize before matching or you need three patterns. Constant-fold,
orient comparisons, flatten and/or, push negations to leaves. Also computes true arity.

### The fork this exposes (= open decision #2)

**Recognition:** users write arbitrary arithmetic, compiler detects known shapes. Elegant
but *silently fragile* — a slightly unusual phrasing misses the pattern, falls to step 4,
and the puzzle is 40× slower with no error.

**Declaration:** `alldiff` and `sum` are builtins; macros compose them. The compiler never
recognizes anything because the shape is in the source. Predictable, no silent cliffs, but
the builtin set must be right up front.

Destroying structure and then trying to recover it is a classic compiler mistake. Small
primitive set + deep expansion means everything bottoms out in arithmetic and you *must* do
recognition to get the structure back.

**Build regardless:** make the compiler report which encoder it picked.
```
c killer cage (r2c3,r2c4,r3c3): sum encoder, 41 clauses, 12 aux
c quad (r5c5): enumerated, 6561 tuples -> 892 clauses
c whispers line 3: chain -> 8 binary tables, 144 clauses
```
Turns "why is this slow" from a mystery into a line of output, and it is exactly the data
Phase 7 wants.

---

## 7. Solve-time parameters vs solve-time structure

Two different problems, two different techniques.

**Solve-time parameter** (arrow: `sum(tail) == value(head)`) — the target is unknown but its
domain is 1..9. Enumerate and guard:
```
(¬x[head][v] ∨ <constraint with v substituted>)
```
Any clause-based encoder becomes conditional for free: **append `¬g` to every clause it
produces.** One wrapper, no conditional encoder variants.

And the arrow is cheaper than 9× — `s[i][t]` describes the *cells*, not the *goal*, so the
chain is built once and the nine copies collapse to nine clauses:
```
(¬x[head][v] ∨ s[n][v])     for v in 1..9
```
An arrow costs a killer cage plus nine clauses. Watch for reusable aux variables whenever
you find yourself duplicating an encoder.

**Solve-time structure** (sandwich: which cells get summed) — cannot enumerate, too many
configurations. Fold it into the DFA state (§4).

**Smell test:** guarding on one cell's value is fine (9×). Guarding on two is 81× and means
you are in the structure case and have not noticed.

---

## 8. Representation: one-hot vs order encoding

`x[r][c][v]` = "cell holds v" is a **choice**, not a given.

**Order encoding:** `y[r][c][v]` = "cell ≥ v", for v in 2..9. Eight vars per cell. Only
axiom is the monotone chain `y[v] → y[v-1]`, seven clauses.

Count the satisfying assignments: the chain forces one drop point, nine places it can drop.
**Nine assignments, nine values, bijection.** Exactly-one is not encoded efficiently — it is
*not encoded at all*. It became a property of the representation.

```
                one-hot          order
per cell        9 vars, 37 cl    8 vars, 7 cl
grid            729 / 2997       648 / 567
```

The spec already flagged this: *"the first two encode facts the grid representation gave for
free."* Order encoding stops paying that cost. General lesson: **the cheapest constraint is
one your representation makes unrepresentable.**

**But check the bill.** All-different gets worse: `a = v` becomes `y[a][v] ∧ ¬y[a][v+1]`, so
"a and b differ at v" is a **four-literal** clause. Same clause count, four times the width,
and a 4-clause needs three falsifications before it propagates. Loses arc-consistency. Same
clause count *and* worse — a clean example of "smaller is not reliably faster."

**Channelling: have both.** Keep `x` for alldiff, `y` for comparisons, link them:
```
x[c][v] ↔ y[c][v] ∧ ¬y[c][v+1]
```
With channelling in place you *still* do not need the 36 AMO clauses per cell — the
definition makes exactly-one structural and `x` inherits it. One-hot propagation on
alldiff, order-encoding cheap thermos, neither paying for exactly-one.

Two follow-ons: `x` appears only negatively in alldiff, so polarity may let you drop half
the channelling clauses. And "which view does this instruction consume" becomes information
the constraint layer must carry — a typing question, and the concrete form of decision #6.

**Decide now / decide later:** Phase 6 can pick one-hot and ship. What must be decided now
is whether the constraint layer can *express* that a constraint wants a particular view. If
yes, swapping and channelling is a Phase 8 pass with benchmark data behind it. If no, it is
a rewrite.

---

## 9. The AMO family

```
ALO   at-least-one   one clause: (x1 ∨ ... ∨ xn)
AMO   at-most-one    the interesting one
EO    ALO + AMO
```

`alldiff` over a region is not a primitive — it is nine AMOs, one per value.

```
encoding      clauses      aux      mechanism
pairwise      n(n-1)/2     0        (¬xi ∨ ¬xj) for every pair. The ≠ table.
sequential    ~3n          n-1      si = "seen one already"; si-1 → ¬xi.
              (Sinz)                One-bit version of the running-sum trick.
commander     ~3n          ~n/2     group them, one var per group, recurse
binary        n log n      log n    ⌈log n⌉ bit code per position. Weak.
```

**Arc-consistent** = the instant one literal is true, unit propagation forces all others
false. Pairwise, ladder, and commander manage it; binary does not — the solver has to
*search* for facts the others hand over free. That is the mechanism behind "smaller is not
reliably faster."

**Honest note:** at fixed 9×9 every AMO in the project is n=9, where pairwise is 36 clauses
and wins outright. Cages max at 9 cells too. So the family matters for two other reasons:
it is the cleanest thing to *measure* in Phase 7 (four encodings, identical semantics, one
line to swap), and it is the on-ramp to `at-most-k` → `sum = k`, which is genuinely
contested. The ladder generalizes to a k+1-state counter; commander generalizes to a
totalizer.

---

## 10. Heuristics

**An aux variable pays off when it makes a global constraint local.** `s[i][t]` turned one
9-way coupling into nine independent ternary steps — that is the win, not the smaller
clause count. Aux vars that factor nothing are pure loss: bigger search space, diluted
learned clauses.

1. **The currency is propagation, not size.** When the solver makes one decision, how much
   does unit propagation derive for free? Every such fact is one it does not search for.
2. **Short clauses are gold.** Binary propagates on one falsification; a 4-clause needs
   three. Solvers keep binary clauses in a faster data structure. More short clauses beats
   fewer long ones.
3. **Make the representation carry the constraint.** Highest leverage available. See §8.
4. **Redundant clauses are often a win.** "Every value appears at least once per row" is
   implied by pigeonhole and still speeds solving — it gives propagation a shortcut it
   would otherwise have to find by search. A real technique, not a hack.
5. **Move deductions to compile time.** A 3-cell cage summing to 7 admits only {1,2,4}, so
   six values per cell die as unit clauses before the solver starts. Compile time is free.
6. **Unit clauses are the best output.** They eliminate a variable outright.
7. **Decompose along structure.** A chain of binary constraints beats one wide one.
8. **Symmetry breaking, situationally.** Irrelevant with givens; can be decisive on the
   near-empty and UNSAT benchmark cases.

**Overriding all of it:** none of this is a theory. It is empirical, per-solver, sometimes
per-instance. And **CaDiCaL will preprocess your encoding** — bounded variable elimination
may delete your aux variables and rewrite two encodings into the same formula, erasing the
difference you were measuring. Run Phase 7 with preprocessing both on and off: off measures
your encoding, on measures what users experience. They can disagree.

---

## 11. The language, as designed

The shape that came out of the Phase 1 discussion. Everything here is a decision, not a
survey; §13 holds what is still open.

### Source

One `.sud` file holding **defines**, **rules**, and **givens** together.

### A define is one of three things

| kind | what it is | how it lowers |
| --- | --- | --- |
| **boolean expression** | `&`, `\|`, `!` over calls and comparisons | direct clauses; Tseitin only where needed |
| **fold / DFA** | declared finite state + step function + accept | table-driven chain encoder |
| **builtin** | compiler-provided (`unique`, …) | hand-written encoder (AMO/ALO) |

Defines may **nest**: a boolean expression can call a fold or a builtin. That uniformity is
what makes the grammar small, and it is also the thing that drags reification back in.

`→` is not an operator. `!a | b` is implication, and `{&, |, !}` is functionally complete,
so nothing is lost — one fewer precedence level in the parser.

### Loops

Unrolled at compile time; the loop variable ranges over a **compile-time known** domain.
Three domains are needed, not one:

- **cells** — anti-knight, anti-king (each cell × an offset list)
- **regions** — `for each row: unique(row)`
- **puzzle data** — `for each cage: killer(cage, n)`

A loop whose body is independent per iteration is a *conjunction*, and CNF is already a
conjunction, so "unroll" and "emit" are the same operation. No connective is built.

### The fold, precisely

```
fold running_sum(target: int) over ordered R {
    state total: 0..45 = 0          <- domain MUST be finite and compile-time enumerable
    step (total, v) -> total + v    <- pure compile-time code; v is bound to each of 1..9
    accept total == target
}
```

At compile time the compiler enumerates `|S| × 9`, evaluates the step body on concrete
integers, and records `(state, value) -> next_state | REJECT`. **One encoder** consumes that
table and emits the chain (§4). `sum` is not special; thermo, whispers, non-consecutive,
alldiff, and sandwich are the same machinery with different state.

The subtlety worth re-reading: inside `step`, `v` *looks* solve-time but is bound to concrete
ints during enumeration. It is compile-time code written in terms of a solve-time thing.

**State explosion is the user's problem, and the compiler must make it visible.** Combining
constraints in one fold multiplies state spaces — "sums to 30 **and** all different" as a
single fold is `512 × 46 = 23,552` states (~1.9M clauses); as two folds it is ~45k. Same
meaning, 40× apart, and only the user can fix it. Report `|S| × cells × 9` and warn past a
threshold. A language with a visible cost model beats one where performance is folklore.

Nearly free companion: since the table is enumerated anyway, brute-force the fold over a tiny
region and print the tuples it accepts. That is §3's "table as reference semantics" pointed at
debugging, and it catches the classic fold bugs (wrong initial state, a missing step case
silently rejecting) immediately.

### Lowering

```
sugar                killer, thermo, whispers, anti-knight, windoku, ...
   |  expansion: inline defines, unroll loops, resolve geometry
semantic core        what the constraint MEANS
   |                   - quantified condition over concrete cells
   |                   - fold with declared state
   |                   - builtin (alldiff, ...)
   |                   - boolean structure over the above
   |  ENCODER SELECTION   <- dispatches on meaning, size/arity, AND polarity
encoding core        clauses + aux vars
   |  printer, no logic
DIMACS
```

The core stays **semantic**, never an encoding. If the DFA became the core primitive, the
encoding decision would have already been made in the frontend, `unique` would cost 41,000
clauses instead of 324, the Phase 5 diff against Phase 0 would be unreachable, and Phase 7
would have nothing left to vary. *A constraint belongs in the core iff it has an encoding
meaningfully better than what desugaring would give it.*

### Boolean structure: what actually needs Tseitin

Every define is asserted positively at the root, so most shapes cost nothing:

| expression | encoding |
| --- | --- |
| `a & b & c` | three assertions — free |
| `a \| b \| c` over literals | one clause — free |
| `!a` | one unit clause — free |
| `(a & b) \| c` | **the only shape that forces an aux variable** |

AND-under-OR is the sole trigger. Build the recursive walk anyway — it is the clean general
answer — but do not expect it to fire often.

The walk: post-order, each node returns a **literal** that is true iff the node holds; a
hash-cons map shares structurally equal subterms. Special-case the root — a top-level
assertion emits its clauses directly rather than defining `out` and asserting the unit.

**Full Tseitin, not Plaisted–Greenbaum.** Both gate directions always. PG saves clauses (not
variables), but it makes the cache key polarity-dependent, and a cache hit that skips the
un-emitted half is silently unsound — admits extra models, on some puzzles and not others.
Dropping PG deletes that bug class entirely. The cost: the fold encoder can no longer assume
positive-only, so it emits both chain directions everywhere (~2×; a 9-cell killer cage goes
~3,700 → ~7,400 clauses).

**The hash-cons map is the auxiliary variable allocator — this settles decision #6.** One
place mints fresh variables, one place knows what each means, and "aux var 4127 = the accept
state of the killer fold on cage 3" falls out for free, which is what Phase 8's unsat core
will want.

### Reification

Needed only when a constraint appears under `!` or inside a `|`.

**Folds** reify by pinning an output variable to the accept states — but only if the chain is
*functionally determined*, which one-directional clauses do not give you. Verified: with
backward clauses only, `out` came back **false** on assignments that genuinely satisfied the
constraint. Both directions plus a fully pinned layer 0 fixes it.

**Builtins** are the asymmetric case, because AMO/ALO encode *all-different* well but its
negation not at all — `!unique(R)` means "some two cells share a value," a different
constraint with a different natural encoding. Two routes:

| route | cost | notes |
| --- | --- | --- |
| generic: name each emitted clause, then `u ↔ AND(...)` as a **balanced tree** | ~650 aux, ~1900 clauses, all width ≤ 3 | works for *any* builtin, mechanically |
| hand-written: `p[v] ↔ "v appears ≥2 times"` via counters, `u ↔ ¬(p₁∨…∨p₉)` | ~160 aux, ~250 clauses | alldiff-specific cleverness |

Build the generic one — it is ~40 lines, unblocks every builtin under `!` and `|` at once,
and means nesting is never a compile error. Specialize only if Phase 7 says the factor
matters. Tree the AND rather than emitting it flat: a flat n-ary AND gate produces one
325-literal clause that cannot propagate until 324 of its literals are false.

**But check whether any of this ships in Phase 6.** Walking the twelve target variants, the
boolean-looking parts all live somewhere cheaper — whispers' `|v − prev| ≥ 5` and
non-consecutive's `≠ 1` are inside step functions (compile-time), arrows are the §7 guard
trick, sandwich's branching is absorbed into phase state, quad is one ALO clause per digit,
and miracle is a conjunction of three top-level assertions. Kropki is the first variant that
would force reification, and it is not on the list. Deferring is not foreclosing.

### The principle underneath

**The right encoding depends on how a constraint is used, not only on what it means.**
Positive-only lets you pick representations that are cheap to satisfy but expensive to
refute — a great trade right up until something needs to refute them. That is why polarity
joins size and arity as a dispatch input to encoder selection, and why the same semantic node
has three or four backends.

---

## 12. Decided

- **Single `.sud` file** holding defines, rules, and givens. Settles decision #4, and hands
  over #5 — givens live in the same compilation unit, so compile-time propagation becomes
  just another pass instead of cross-file plumbing. Cost: recompile per puzzle (instant at
  ~12k clauses), and Phase 7's corpus becomes template + givens generation.
- **Three define kinds**: boolean expression, fold/DFA, builtin. Nesting allowed between them.
- **Operators are `&`, `|`, `!`.** No `→`; it is `!a | b`.
- **Full Tseitin, no Plaisted–Greenbaum.** Simpler, and deletes the polarity-cache bug class.
- **One fold encoder**, parameterized by the enumerated transition table — not one per rule.
- **The semantic core is not an encoding.** DFA is a lowering, not a primitive.
- **Generic reification as the fallback**, hand-written reified encoders only where measured.
- **Decision #6 (aux var allocation): the hash-cons map**, plus a counter.

## 13. Still open

- **Region construction (decision #3).** The biggest hole. Need a vocabulary: cell literals,
  offset arithmetic, comprehensions/filters, set ops. Both of the spec's design tests are
  really tests of this — if `box(i)` is a geometry expression rather than a builtin table,
  anti-knight probably comes free from the same mechanism.
- **Out-of-bounds partiality.** Anti-knight at r1c1 has **two** valid moves, not eight. Is
  `r1c1 + (2,1)` an error, a nullable, or does it silently vanish? Silent vanishing is
  probably right, but it makes region construction a *filter* rather than a *map*, and it
  must be uniform or edge cells are subtly wrong in a still-satisfiable way. Silent wrong
  answers, not crashes.
- **Ordered vs unordered regions (decision #1).** Does any target variant have a region with
  no natural order? If not, order is always available and "unordered" is a property of the
  constraint, not the region. Separate question: quad (a cell with a *role* plus data) and
  arrow (distinguished head + ordered tail) may not be regions at all. Note a fold over an
  *unordered* region imposes an arbitrary order anyway — harmless for correctness, but it
  changes clause structure, so know you are doing it.
- **Recognize vs declare (decision #2).** See §6. The encoding-side argument is stronger
  than the syntax-side one. Related: if a user's fold happens to *be* alldiff, do you
  recognize it and dispatch to the good encoder, or emit what they wrote? Emitting what they
  wrote is probably right — "my macro got 100× slower when I renamed a variable" is a bad
  property for a language to have.
- **The fold's state type grammar.** Bounded ints (`0..45`) and small enums cover everything
  on the target list; alldiff would want `set<1..9>` (512 states), and admitting set types
  commits the frontend to a real type system. Also: are bounds annotated or inferred?
  Annotated is far easier to compile and gives better errors.
- **Explicit REJECT sink, or implicit "no step matched"?** Implicit is nicer to write, but a
  fold with implicit rejection **cannot be negated** — there is no state representing failure.
  With an explicit sink, negation is complementing the accept set. Cheap now, ugly to retrofit.
- **`accept` as a predicate or as a designated state set?** Predicate reads better; the
  compiler just evaluates it over every state at compile time to get the set — but only if it
  is pure.
- **Comparisons need solve-time values on both sides.** Arrow is `sum(tail) == value(head)`.
  Designing the primitive as `<expr> ⋈ <int literal>` excludes it.
- **Naming/scope.** `let` bindings or top-level definitions; cages defined once and
  constrained twice (sum *and* alldiff); miracle = three rulesets composed.
- **Macro semantics.** `#define` spelling implies textual substitution and its hygiene
  problems; what was actually described is a **function** with typed parameters. Then the
  AST node is uniform — `Def(name, params: [(name, Type)], body)` — and kropki vs quad
  differ only in the type list. The real design work is the *type grammar*: `Cell`, `Int`,
  `Region`, `Set<Int>`. Keeping it minimal is the fight. Since defines may call each other,
  **the call graph needs cycle detection** — `a → b → a` otherwise loops forever in expansion.
  Fifteen lines in Phase 3 name resolution, and the error should read
  `recursive definition: a → b → a`, not a stack overflow.

## 14. Build in from day one

- **Source spans on every AST and IR node.** Needed for Phase 2–3 error messages, but the
  real reason is Phase 8's unsat core: "cage C conflicts with the thermo on row 4" requires
  provenance surviving *every* pass down to individual clauses. Free now, miserable to
  retrofit.
- **Deterministic emission order.** The Phase 5 milestone is a diff against the Phase 0
  reference. That is only readable if clause order is stable — no iterating over sets or
  dicts where order leaks into output.
- **A symbol table as a compiler output.** The pipeline has a decoder but nothing tells it
  which variable is which cell. In Phase 0 that is hardcoded `get_cell`. With aux variables
  and two possible value encodings it becomes a real compile-time artifact that must be
  emitted alongside the CNF — side file, or `c` comment lines through the printer. Needed
  for the Phase 6 end-to-end milestone, and it is what a debugger or unsat core would read.

---

## Appendix: a fully worked DFA encoding, verified

Two cells, domain {1,2,3}, constraint `a + b = 4`. The truth table says
`{(1,3), (2,2), (3,1)}`.

**Variables**
```
 1  2  3    x[a][1..3]     cell a, one-hot
 4  5  6    x[b][1..3]     cell b, one-hot
 7 .. 11    s[0][0..4]     state after 0 cells
12 .. 16    s[1][0..4]     state after 1 cell
17 .. 21    s[2][0..4]     state after 2 cells
```
The state is one-hot too. That is why this works: states are just more booleans.

**Clauses** (44 total)
```
exactly-one     1 2 3 0    -1 -2 0   -1 -3 0   -2 -3 0
                4 5 6 0    -4 -5 0   -4 -6 0   -5 -6 0

base            7 0        -8 0   -9 0   -10 0   -11 0

transitions     -21 -4 15 0        s[2][4] and b=1 -> s[1][3]
(layer 2, t=4)  -21 -5 14 0
                -21 -6 13 0

transitions     -15 -1  9 0        s[1][3] and a=1 -> s[0][2]
(layer 1, t=3)  -15 -2  8 0
                -15 -3  7 0

accept          21 0
```
Plus the rest of the transition grid. When `t−v` goes negative the third literal does not
exist and the clause is binary — that combination is impossible.

**Rejecting a=1, b=1 by unit propagation alone**
```
21 asserted            s[2][4]
 4 true (b=1)    -->   (-21 -4 15) forces 15     s[1][3]
 1 true (a=1)    -->   (-15 -1  9) forces  9     s[0][2]
                       but (-9) is a unit clause.  CONFLICT
```
No decisions needed. The chain of forced `s` variables *is* the running sum being computed,
one implication at a time. `a=3, b=1` instead chains to `s[0][0]`, asserted true — accepted.

**Verified by exhaustive enumeration of all 2^21 assignments:**
```
21 vars, 44 clauses
encoding accepts: [(1, 3), (2, 2), (3, 1)]
truth table says: [(1, 3), (2, 2), (3, 1)]
MATCH
```
Exactly the table, no spurious models. This is §3's differential test applied to an encoder
rather than a compiler — and it is the check to run on every encoder you write.
