# Design dimensions

Seven independent knobs from Voelter, *DSL Engineering* ch 4. For each, pick
a deliberate setting; do not let the defaults happen to you.

## 1. Expressivity vs coverage

**Expressivity** = how concise a program is relative to a GPL.
**Coverage** = what fraction of the domain the DSL can express.
A trivially expressive DSL covers one program. A trivially-covering DSL is
just Python. You want: *maximally expressive at full coverage of the
version-one scope*.

Rule of thumb: if a typical program in the DSL is ≥ 5× shorter than the
equivalent direct use of the library, expressivity is good. If agents keep
dropping to raw library calls to do routine things, coverage is bad.

## 2. Semantics & execution

Two sub-decisions:

- **Static semantics**: what can be checked before running? Pydantic
  handles structural checks for free (types, required fields, cardinalities).
  Add custom validators for cross-field invariants. Defer the hard semantic
  checks (e.g. "is this solvable") to the runtime — do not try to build a
  whole type checker.
- **Execution**: interpreter over the Pydantic model, or translation to the
  underlying library's API. For Python DSLs the common choice is a thin
  interpreter layer that builds library objects from Pydantic objects. Keep
  this layer dumb: no business logic.

## 3. Separation of concerns

Put orthogonal concerns in separate **viewpoints** (separate model trees /
Pydantic hierarchies) when any of these hold:

- they are specified by different people or at different times
- they evolve at different rates
- analyses run on one without the other
- one has to be kept private (e.g. contract vs implementation)

Otherwise keep them together — separation has a cost (cross-links,
coordination) that is not free.

## 4. Completeness

Is the DSL self-contained, or is it a partial language that needs host
Python to fill gaps? Two honest options:

- **Complete**: users/agents never write Python for subject matter. Stable
  domains (pension plans, tax, rostering).
- **Incomplete with escape hatch**: 80-90% of real programs are pure DSL;
  edge cases call into Python. Good for evolving domains.

Avoid the middle ground where a typical program mixes DSL and Python in a
confusing way. Either hide Python completely or make the escape hatch
visible and named.

## 5. Language modularity

Plan the DSL as a small **core** + optional **extensions**. In Python this
usually means a core package with the must-have Pydantic models plus
sub-packages that add domain-specific variants (e.g. `core`, `healthcare`,
`retail`). Keep the core ignorant of the extensions.

Prefer:
- modular extension over subclassing
- adding a new primitive to an extension over widening a core primitive

## 6. Concrete syntax (for Python DSLs)

You are not writing a parser, but you still make syntax choices:

- **Constructor-call syntax** — `Shift(person="A", start=8, end=16)`. Most
  obvious. Good when the tree is shallow.
- **Fluent builder** — `plan().add_shift(...).require(...)`. Good when the
  tree is deep or order matters for readability.
- **Operator overloading on expressions** — `Field("x") > 10`. Good for
  predicate languages. Use sparingly — it is magic that hurts agent
  reasoning.
- **Context manager / block** — `with Plan() as p: p.shift(...)`. Good when
  there is an implicit context parameter (a current plan, a current date).

Default: **constructor-call syntax + functional helpers** for composition.
Agents handle this best because it is structurally Pythonic.

## 7. Standard library

Ship a **standard library** of reusable values and helper constructions.
This is the single cheapest win: any idiom you see twice in the analyse
phase becomes a function or a predefined constant in the stdlib.

Examples:
- common constraint functions (`exactly_one`, `at_most_k`, `no_overlap`)
- predefined typical scenarios (`full_time_shift`, `weekend_premium_rule`)
- canonical expression builders (`field`, `literal`, `and_`, `or_`)

The standard library is where the DSL grows without forcing users (agents)
to define new abstractions. It is also the first place to look when an
agent's programs feel verbose.

## A table to fill in

For each new DSL, produce this table before writing code:

| Dimension            | Decision                                          |
| -------------------- | ------------------------------------------------- |
| Expressivity target  | e.g. "≥ 5× shorter than raw or-tools"             |
| Coverage scope       | e.g. "weekly rostering, no multi-site"            |
| Static checks        | e.g. "types + cardinalities + role compatibility" |
| Execution mode       | e.g. "translate to CP-SAT, return solution model" |
| Viewpoints           | e.g. "People / Calendar / Rules"                  |
| Completeness         | e.g. "complete; escape hatch via raw CP expr"     |
| Extension plan       | e.g. "core + healthcare shift patterns"           |
| Concrete syntax      | e.g. "constructor calls + `and_`/`or_` helpers"   |
| Stdlib seeded with   | e.g. "exactly_one, at_most_k, no_overlap"         |
