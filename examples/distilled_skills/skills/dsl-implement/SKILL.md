---
name: dsl-implement
description: Implementation phase — turning a designed Python DSL into Pydantic models, composable functions, and a thin binding to the underlying library (or-tools, a cloud SDK, a workflow engine, etc.). Use after dsl-design has fixed the primitives and paradigm, or when adding a new primitive to an existing DSL. Covers typed primitives, functional composition, constraints, execution binding, and the anti-patterns that routinely break agent-facing DSLs.
---

# Implementation in Python

The substrate is **Pydantic v2 + pure functions + a thin binding layer**.
Every primitive is a frozen Pydantic model; every operation is a function
returning a new model; every program is a value that can be serialised.

## Four concerns, four reference files

- **Typed primitives** — Pydantic patterns for types, identity, optionality,
  composition-vs-reference, weak structure. → [pydantic-types.md](references/pydantic-types.md)
- **Composition** — functional style, expression sub-languages, how primitives
  combine without mutation. → [composition.md](references/composition.md)
- **Constraints** — structural (Pydantic validators), semantic (external
  solver), and the preemptive-vs-reactive choice. → [constraints.md](references/constraints.md)
- **Execution** — binding Pydantic models to the underlying library without
  leaking the library's concepts back into the DSL. → [execution.md](references/execution.md)

And the single most important file:

- **Anti-patterns** — the mistakes that reliably poison agent-facing DSLs.
  Read before and after coding. → [anti-patterns.md](references/anti-patterns.md)

## The one-line shape

```python
from pydantic import BaseModel, Field

class Shift(BaseModel, frozen=True):
    id: ShiftId = Field(default_factory=ShiftId.new)
    start: Hour           # 0..24, half-hour precision if the domain demands
    end: Hour
    role: Role

def solve(plan: Plan) -> Schedule: ...
```

- **frozen=True** on every model. Values, not objects.
- **Identity field** (`id`) separate from names. Always.
- **Narrow field types** (`Hour`, `Role`) rather than `int`, `str`. These are
  `Annotated` types or small frozen models that carry domain meaning.
- **One `solve`/`compile`/`run`** entry point. Everything else is data.

## Do not

- Use inheritance before you have three concrete subtypes.
- Expose the library's objects in the DSL's return types (see
  `references/execution.md`).
- Require the user to construct `Option[T]` by hand; default `None` is
  fine if the domain has one notion of absent.
- Add a `Config`, `Options`, or `Settings` dataclass "for later
  flexibility". Add fields when you need them.
- Build a plugin system, a meta-type, or a DSL-defines-DSLs layer. See
  `references/anti-patterns.md` on "don't go meta".

## Exit criteria

- A realistic program constructed in the DSL round-trips end-to-end:
  Pydantic in → library call → result out.
- Every primitive has at least one test and one example in the module
  docstring.
- The DSL's public surface (the names an agent sees in auto-complete) is
  at most ~20 symbols for a version-one.
