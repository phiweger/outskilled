# Functional composition

A DSL is composable when small pieces combine into larger programs without
special treatment. Pure functions + immutable values + a small set of
combinators is the cheapest way to get there.

## Baseline rules

- **No mutation.** Pydantic models are frozen; operations return new
  values. `plan.with_shift(s)`, never `plan.add_shift(s)`.
- **No side effects in DSL functions.** IO lives at the edges (reading
  inputs, calling the library). The middle is pure.
- **Everything returns a value.** A function that "configures" something by
  side effect is harder for agents to reason about than one that returns
  the configured thing.

## Value-returning operations

```python
class Plan(Model):
    shifts: tuple[Shift, ...] = ()

    def with_shift(self, s: Shift) -> "Plan":
        return self.model_copy(update={"shifts": (*self.shifts, s)})

    def without_shift(self, sid: ShiftId) -> "Plan":
        return self.model_copy(update={"shifts": tuple(s for s in self.shifts if s.id != sid)})
```

Agents love this. Every step of a construction is inspectable and
reversible. The price is allocation cost; for model sizes that fit in an
LLM's context, that cost does not matter.

## Combinators as module-level functions

Prefer module-level functions over methods when:

- the operation takes multiple inputs of different types
- it reads well left-to-right as a pipeline
- it is a general operation, not specific to one type

```python
def overlaps(a: Shift, b: Shift) -> bool: ...
def same_person(a: Shift, b: Shift) -> bool: ...
def group_by_day(shifts: Iterable[Shift]) -> dict[date, tuple[Shift, ...]]: ...
```

## Expression composition

For the expression sub-language, provide small constructors that read like
the math:

```python
def field(name: str) -> Expr:          return Field_(name=name)
def lit(v: int | str | bool) -> Expr:  return Lit(value=v)
def and_(*parts: Expr) -> Expr:        return And(parts=parts)
def or_(*parts: Expr) -> Expr:         return Or(parts=parts)
def eq(l: Expr, r: Expr) -> Expr:      return Eq(left=l, right=r)
def gt(l: Expr, r: Expr) -> Expr:      return Gt(left=l, right=r)
```

A filter in the DSL becomes:

```python
is_weekend_day_shift = and_(
    eq(field("kind"), lit("day")),
    or_(eq(field("dow"), lit(6)), eq(field("dow"), lit(7))),
)
```

Resist operator overloading (`field("dow") == 6`) for the general case.
It feels clever but breaks Python semantics in subtle ways (equality,
boolean coercion, `in`, `__hash__`) and confuses agents. Use it only
inside a narrow, well-documented expression DSL where the surprise is
intentional and callsites are obvious.

## Pipelines

For data-shaped DSLs, support a pipeline style:

```python
result = (
    pipeline(trips)
      .filter(lambda t: t.is_business)
      .map(lambda t: t.distance)
      .reduce(sum)
)
```

If the domain is heavily pipeline-shaped, this belongs in the standard
library. If the shape is mostly trees + constraints, stay with the
Plan/Shift-style constructors.

## Declaration over implementation

Given two equivalent formulations, prefer the one that leaves execution
details to the engine:

```python
# good — the engine can parallelise or fuse passes
total = sum(t.distance for t in trips)

# bad — forces linear ordering the domain did not require
total = 0
for t in trips:
    total += t.distance
```

This is cheap to follow in Python and pays off every time a downstream
engine (your `solve()` function) wants to reorder, batch, or parallelise.

## When to break purity

- At the top-level entry point (`solve`, `run`, `compile`).
- In explicitly named IO helpers (`load_plan`, `export_schedule`).
- Inside tests, for convenience.

Everywhere else, purity is the invariant. Make it a code-review rule;
violations are almost always a sign the paradigm split is wrong.

## One-line summary

Frozen models; value-returning operations; expressions as small functions,
not operators; pipelines where they read well; impurity only at the edges.
