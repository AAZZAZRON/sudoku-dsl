# Ideas / topics to explore

Running list of compiler concepts worth digging into, from thinking out loud about
where this project could go. Not a plan — just things to chew on.

## Diagnostics
- Source location tracking (`Span`?) threaded through lexer -> parser -> AST ->
  error messages. Currently errors have no line/col.
- Error recovery: parser currently bails on first error. Look into panic-mode /
  synchronizing tokens so multiple errors can be reported per run.

## IR / "AST -> product" isn't just reduction
- Not everything lowers to something smaller. Area sugar (Rows -> Row -> Region/Cells)
  is genuine reduction — no info lost, just canonicalizing *which cells* a constraint
  covers. But something like a Kropki relation isn't sugar for anything simpler — the
  relation *is* the payload. Forcing it through the same desugar-to-flat-list pipeline
  doesn't fit.
- Possible reframe: every constraint = (set of cells it ranges over) x (relation/predicate
  that must hold over them). The "where" is genuinely reducible (existing Area machinery).
  The "what" (predicate) might need to be a leaf/primitive that survives to the end
  unmodified, rather than something passes try to eliminate.
- Question to answer for own design: does the current IR encode "what" as cleanly as it
  encodes "where"? If not, that's the gap.

## One frontend, multiple backends
- Standard compiler shape: frontend (lex/parse/analysis, language-specific) produces one
  IR; multiple backends consume the *same* IR to produce different outputs.
  Not "two compilers" — one pipeline that forks after the IR.
  ```
  source -> lex -> parse -> passes -> IR
                                        |-> backend A (rendering)
                                        `-> backend B (constraint model)
  ```
- Danger sign: if the IR isn't rich enough for a given backend, that backend starts doing
  its own inference/parsing to recover missing info -> now there are quietly two compilers.
- Different backends want different *projections* of the IR (renderer wants geometry/
  grouping, constraint backend wants the logical predicate) — ties back to the "where vs
  what" split above.

## Fuzzing at the AST level vs text level
- Current fuzzer builds AST nodes directly, skipping lex/parse entirely -> no source text
  -> no meaningful line/col to report. Diagnostics-via-source-location is a frontend
  concept; AST-level fuzzing bypasses the frontend.
- Two options depending on what's actually being tested:
  - AST/structure-level fuzzing (current): fast, good for stress-testing *passes*
    specifically, but zero lexer/parser coverage and no natural "where."
  - Text/grammar-level fuzzing: generate valid-ish source strings, run through the real
    lexer/parser, get real diagnostics for free, but exercises (and requires trusting)
    the parser too.
- For AST-level fuzzing, the relevant "diagnostics" concept isn't line numbers, it's
  **shrinking/minimization** (QuickCheck-style): when a random tree triggers a failure,
  automatically mutate it smaller while it still reproduces, instead of reporting the
  raw giant random tree.
- Alternative/complement: an unparser (AST -> DSL source text) purely for
  human-readable failure reports — also just... a third backend.

## MLIR (reference topic)
- IR framework (LLVM subproject, originally Google/TensorFlow) built around the idea that
  forcing every domain into one canonical low-level IR loses information domains need.
- Core primitives: **Operation** (name, operands, results, attributes, optional nested
  **regions**), **Region/Block** (structured control flow can stay structured — a loop is
  one op with a body region, not immediately flattened to basic blocks + branches), SSA
  values, extensible **Types**/**Attributes**.
- **Dialects**: coexisting op/type/attribute vocabularies in the same IR module
  (`tensor`, `linalg`, `affine`, `scf`, `arith`, `llvm`, ...). Nothing is forced into a
  shared vocabulary before it's ready.
- **Progressive lowering**: dialect-conversion passes move things only slightly lower at
  a time (`tensor -> linalg -> affine/scf -> llvm`), preserving high-level structure as
  long as something downstream still wants it, discarding it only when nothing does.
- Direct echo of the Kropki/"where vs what" question: MLIR is essentially an institutional
  admission that semantically distinct things are allowed to keep their own
  representation and get consumed by their own specialized logic, rather than being
  forced through one reduction.

## Other topics mentioned, not yet explored
- Symbol tables / scope as a distinct concept from ad-hoc context threading.
- Golden/example-based testing with a combinatorial generator (own TODO in notes.md).
- Differential testing (two implementations/versions, same input, diff results).
- Dataflow analysis (reaching definitions, liveness) — fixed-point iteration generalizes
  surprisingly close to constraint propagation.
- Incremental compilation (salsa-style) — relevant to the "recheck one cell on edit"
  frontend idea in notes.md.
