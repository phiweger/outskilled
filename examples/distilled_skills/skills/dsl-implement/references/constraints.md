# Constraints

Pydantic's type system handles *structural* correctness (required fields,
cardinalities, enum membership) for free. Everything else is a constraint
you write. Decide up-front what is enforced where.

## Three layers

1. **Structural** (free, automatic) — Pydantic types, `Literal`, narrow
   Annotated types.
2. **Local invariants** — single-model cross-field rules, checked at
   construction time. Pydantic `@model_validator(mode="after")`.
3. **Semantic / global** — rules that span multiple models, or that depend
   on the underlying library's solver to decide.

## Structural — preemptive by default

Make the illegal unrepresentable whenever reasonable:

```python
class Shift(Model):
    kind: Literal["day", "night", "on_call"]
    start: Hour
    end: Hour
    role: Role
```

`kind` cannot take an unknown value; no validator needed. This is the
*preemptive* style — the invalid state simply does not exist.

## Local invariants — explicit validators

When the rule crosses fields, use a validator:

```python
from pydantic import model_validator

class Shift(Model):
    start: Hour
    end: Hour

    @model_validator(mode="after")
    def _end_after_start(self) -> "Shift":
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must be after start ({self.start})")
        return self
```

Rules of thumb for validators:

- One rule per validator. Easy to test, easy to read in an error message.
- Keep the message concrete — include the offending values. Agents (and
  humans) debug faster with real numbers than "invalid value".
- No side effects.
- No IO.

## Semantic / global — delegate to the solver (or a dedicated pass)

"Is this roster satisfiable?" is not something Pydantic can answer. Neither
is "does this expression type-check across all its uses?". These go to a
separate pass or to the underlying library.

Three sensible patterns:

### 1. Encode as library constraints

If the underlying library is a solver (CP-SAT, Z3, MILP), turn each
domain constraint into library constraints at the execution boundary:

```python
def to_cp_sat(plan: Plan) -> cp_model.CpModel:
    m = cp_model.CpModel()
    # ...variables...
    for rule in plan.rules:
        apply_rule(m, rule)     # each rule translates itself
    return m
```

### 2. Run analysis passes over the Pydantic tree

For constraints independent of the solver (name uniqueness, "every rule's
referenced person exists"), write a pure function over the model and
return a list of violations:

```python
class Violation(Model):
    path: str              # "plan.shifts[3].person"
    message: str

def check_references(plan: Plan) -> list[Violation]: ...
def check_unique_ids(plan: Plan) -> list[Violation]: ...
```

Aggregate them in one `validate(plan) -> list[Violation]` and run it
before `solve`. This is the *reactive* style.

### 3. Invariants enforced by construction

Pre/post-conditions on DSL functions: `with_shift` rejects a plan that
would become invalid. Useful for frequent operations; overkill for rare
ones.

## Preemptive vs reactive: how to choose

Preemptive (impossible to express the bad state):
- pick when users would not wonder why the option is missing
- cheap to implement (a narrow type)
- hurts when users have a legitimate reason to express partial/draft states

Reactive (the bad state is writable but flagged):
- pick when you need to explain *why* something is invalid, with offending values
- pick when partial/draft programs must be expressible during construction

The default mix: preemptive for enumerations and ranges, reactive for
cross-model rules.

## Constraints as first-class citizens

If the domain has many similar constraints, make the constraint itself a
type:

```python
class Constraint(Model):
    kind: Literal["exactly_one", "at_most_k", "no_overlap", "forbid_pair"]
    # ...parameters...
```

This lets the standard library provide helpers (`exactly_one(...)`,
`no_overlap(...)`) that produce `Constraint` values. Agents compose
constraints; the engine translates them. This is the backbone of most
declarative DSLs over optimisation libraries.

## Error messages are the UI

For every validator and every analysis pass, the message is the primary
interface for the agent. Include:

- the path in the model (`plan.shifts[3].role`)
- the offending value and the expected one
- a short action (`"rename this role or add it to the role stdlib"`)

Bad: `ValueError`.
Bad: `"invalid role"`.
Good: `"Unknown role 'DOCTOR' at plan.shifts[3].role; known roles are NURSE, JUNIOR_NURSE, TECH. Add DOCTOR to the role stdlib or use an existing one."`

An agent that can fix its own bad input from the error message will iterate
three times faster than one that asks a human.

## One-line summary

Structural checks preemptive; local invariants via Pydantic validators;
semantic checks via library solver or dedicated passes; constraints as
first-class types when the domain calls for it; error messages are the
primary interface.
