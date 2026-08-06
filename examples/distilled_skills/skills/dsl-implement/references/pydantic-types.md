# Typed primitives with Pydantic

The Pydantic model is the atom. A DSL is a small vocabulary of frozen,
narrowly-typed models that together describe programs in the domain.

## Baseline rules

- `BaseModel` with `frozen=True, extra="forbid", validate_assignment=True`.
  Values, not objects; unknown fields are errors.
- Every model has a separate `id` field for identity (UUID or a domain-keyed
  ID type). Names are for humans, not references.
- Narrow field types. `int` is almost never the right type; `Hour`,
  `Minutes`, `Count` carry meaning. Define them once.

```python
from pydantic import BaseModel, ConfigDict, Field, AfterValidator
from typing import Annotated
from uuid import UUID, uuid4

class Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", validate_assignment=True)

class ShiftId(Model):
    value: UUID
    @classmethod
    def new(cls) -> "ShiftId": return cls(value=uuid4())

def _in_range(lo: int, hi: int):
    def _check(v: int) -> int:
        if not lo <= v <= hi:
            raise ValueError(f"{v} not in [{lo}, {hi}]")
        return v
    return _check

Hour = Annotated[int, AfterValidator(_in_range(0, 24))]
```

## Composition vs reference

Decide per relationship — this is the single most consequential structural
choice. The `dsl-design` skill's pattern catalogue covers the underlying
trade-off (Composition vs Reference) in full.

```python
# Composition: B is part of A; lifecycle tied to A.
class Order(Model):
    id: OrderId
    items: tuple[OrderItem, ...]     # nested => composition

class OrderItem(Model):
    id: OrderItemId
    product_id: ProductId            # reference => ID only
    quantity: PositiveInt
```

- Composition → nest the Pydantic model. Changing ownership means moving
  the object.
- Reference → store the *id*, look up at runtime. The referenced thing
  lives independently.

Do not mix: if an `OrderItem` contains a full `Product` and also lives in
an `Order`, you have duplicated state and will get inconsistency bugs.

## Types and Instances (user-defined shortcuts)

Users of the DSL should be able to define reusable configurations without
subclassing. Factory functions beat inheritance:

```python
def morning_shift(person: PersonId) -> Shift:
    return Shift(person=person, start=6, end=14, role=Role.NURSE)

# later
plan.add(morning_shift(alice))
plan.add(morning_shift(bob))
```

Only introduce a subclass if the subtype *means* something the general type
does not — and even then, prefer a `kind: Literal[...]` discriminator:

```python
class Shift(Model):
    kind: Literal["day", "night", "on_call"]
    # ...
```

Pydantic handles the dispatch with `Discriminator("kind")` when needed.

## Parametrisation over specialisation

A `BlackDog` is a `Dog(color="black")`, not a subclass. Variation becomes
a field with a default; the type stays flat.

```python
class Dog(Model):
    color: Color
    size: Size
    bark_style: BarkStyle = BarkStyle.NORMAL
```

Only introduce `class Retriever(Dog)` when a retriever has fields a generic
dog does not, and the difference is stable.

## Context parameters

When many operations need the same background values (a current date, a
solver session, a tenant), bundle them into a context object rather than
threading ten parameters:

```python
class Context(Model):
    as_of: date
    session: SessionId
    fx_rates: Mapping[Currency, Decimal]

def eval_rule(rule: Rule, ctx: Context) -> RuleResult: ...
```

This is HTUAA's *implicit parameters as a context object*. Agents handle
`ctx.as_of` much better than a positional `as_of` that sometimes defaults
to today.

## "Nothing" — pick one

For each optional field, decide what missing *means*:

- `field: T | None` — single sentinel meaning "not set". Default.
- `field: T` with a validator rejecting zero/empty — absence is disallowed.
- `field: Union[T, Unknown, NotApplicable]` — distinct semantic states.

Do not make callers construct `Option[T]` manually; they will forget. Do
not use `-1` as "missing". Do not use the empty string as "missing".

## Identity-bearing primitives

Any primitive an agent might reference by id gets:

- an `id` field (UUID or typed domain ID)
- a `name` field (human-readable, unique or not, your choice)
- a lookup helper `by_id(container, id_)` in the module

```python
class Plan(Model):
    shifts: tuple[Shift, ...]

def shift_by_id(plan: Plan, sid: ShiftId) -> Shift:
    for s in plan.shifts:
        if s.id == sid: return s
    raise KeyError(sid)
```

Do not derive identity from the name. Renames are common; broken
references are not acceptable.

## Weak structure for the expression sub-language

Most DSLs need an expression layer (filters, predicates, computed fields).
Use Weak Structure: a minimal, composable set of expression nodes, plus
validators. This lets the DSL grow without new primitives.

```python
class Expr(Model): ...
class Field_(Expr): name: str
class Lit(Expr): value: int | str | bool
class Eq(Expr): left: Expr; right: Expr
class Gt(Expr): left: Expr; right: Expr
class And(Expr): parts: tuple[Expr, ...]
class Or(Expr): parts: tuple[Expr, ...]
# ...enough to cover the 80%; fall back to a Call(fn, args) for the rest.
```

Discriminate with a `kind: Literal[...]` field for Pydantic's tagged-union
support. See `composition.md` for how these compose.

## One-line summary

Pydantic models are the DSL's vocabulary; narrow types carry the meaning;
identity lives in separate fields; composition nests, reference stores ids;
parametrisation beats subclassing; expressions are weak-structured.
