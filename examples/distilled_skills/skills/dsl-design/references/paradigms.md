# Behavioural paradigms

A DSL always has a structural side (the data) and, usually, a behavioural
side (what the data *does* or *means* when executed). Borrow the
behavioural paradigm; do not invent your own.

## The paradigms

| Paradigm           | What it is                                                               | Fits when                                              | Python shape                                            |
| ------------------ | ------------------------------------------------------------------------ | ------------------------------------------------------ | ------------------------------------------------------- |
| **Declarative**    | Describe *what*, not *how*; engine finds a solution.                     | Optimisation, configuration, constraint satisfaction. | Pydantic models + `solve(model) -> result`.             |
| **Functional**     | Expressions and pure functions; no mutable state.                        | Calculations, transformations, derivation.            | Dataclasses + `map`, `filter`, `reduce`; no mutation.   |
| **State-based**    | Explicit states + transitions + actions.                                 | Protocols, workflows, session handling.               | `Enum` states + `@transition` dispatching.              |
| **Rule-based**     | Conditions → actions, evaluated to fixpoint; no predetermined order.     | Business rules, tax, eligibility, policy.             | A list of rules applied until nothing changes.          |
| **Imperative**     | Sequence of instructions changing state.                                 | Recipes, scripts, procedural setup.                   | Plain Python functions over a context object.           |
| **Dataflow**       | Variables with dependencies; recompute on change.                        | Spreadsheets, ETL, signal processing.                 | A DAG of `Node`s; recompute by topological sweep.       |
| **Reactive/event** | Behaviour triggered by events.                                           | UI, IoT, stream processing.                           | Callbacks, async generators, pub/sub.                   |

## Picking one (or two)

- Most DSLs have **one dominant paradigm** plus **expression-level
  functional** for in-the-small computations (a `where_clause: Expr` that
  filters a list, a `rate: Expr` that computes a fee).
- Mixing two paradigms is fine when each owns a clearly separate viewpoint:
  e.g. declarative data + functional rules + state-based lifecycle.
- Mixing three is usually a sign the domain is under-analysed.

## Declarative is the default for agent-facing DSLs

Agents are good at filling in typed structures and bad at step-by-step
procedural details. A declarative DSL:

- hides the algorithm (the library) from the agent
- gives the engine (solver, compiler, planner) freedom to optimise
- produces programs that are shorter, which means fewer tokens
- makes static checks possible (can validate before "running")

Shift planning → declarative (constraint programming). Tax calculation →
rule-based with functional expressions. Pipeline config → declarative
(structure + constraints). Agent workflow → state-based.

## When declarative is wrong

- The *how* is the subject matter (e.g. a cooking recipe, a migration
  script, deployment steps). Imperative is honest.
- Users need to step through the algorithm in a debugger to understand
  behaviour. Imperative is easier to debug than declarative, and
  functional is easier than rule-based.

## Expressions: always functional, always first-class

Whatever the top-level paradigm, you will almost certainly need an
**expression sub-language** for computed fields, filters, and predicates.
Keep it functional and pure:

```python
# frozen models, tuples not lists (hashable, comparable, no-mutation)
class Expr(BaseModel, frozen=True): ...
class Field_(Expr):  name: str
class Eq(Expr):      left: Expr; right: Expr
class And(Expr):     parts: tuple[Expr, ...]
# ...
```

An AST like this is the one legitimate place to use subclassing in an
agent-facing DSL — the cases form an algebraic data type, not an object
hierarchy. Everywhere else, prefer parametrisation. See the `dsl-implement`
skill (composition and pydantic-types references) for how to wire this up
with a `kind` discriminator for Pydantic's tagged-union support.

Purity buys you: evaluation on any dataset, caching, analysis,
serialisation, composition. Impure expressions make all of these harder.

## Don't invent a new paradigm

Every custom paradigm has to re-invent semantics, debugging, and tool
support. Pick a well-known one, specialise the names and structures to
the domain, and keep the semantics.
