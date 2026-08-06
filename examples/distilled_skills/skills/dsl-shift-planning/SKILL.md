---
name: dsl-shift-planning
description: Worked example of a Python DSL over Google's or-tools CP-SAT for shift planning / rostering. Use when the user asks for a concrete shift planning DSL, when illustrating how the four phases (analyse / design / implement / validate) combine on a real problem, or as a template to copy when building a similar optimisation DSL over a different library (MILP, Z3, pulp). Concrete recipes for CP-SAT translation live in references/cp-sat-recipes.md.
---

# Shift planning DSL over or-tools CP-SAT

This skill is a *template*, not a finished library. It walks through how
the other four skills (`dsl-analyze`, `dsl-design`, `dsl-implement`,
`dsl-validate`) combine on a concrete case: wrapping Google's CP-SAT
solver so an agent can describe a shift planning problem in domain terms
instead of constraint-programming terms.

Use it as a reference when:
- a user asks "wrap or-tools for shift planning" (the original motivating
  example for this skill set)
- building a DSL over any similar optimisation library (MILP, Z3, pulp),
  where the shape — typed primitives + constraints + `solve()` — is the
  same

For CP-SAT-specific translation recipes, see [cp-sat-recipes.md](references/cp-sat-recipes.md).

## Glossary (from the `dsl-analyze` phase)

```
Person      — someone who can be assigned to shifts; has skills and availability
Role        — the skill category required for a shift (e.g. NURSE, TECH)
Shift       — a contiguous block of time on a specific day that needs coverage
Demand      — the number of people with a given role required over a time window
Assignment  — one person taking one shift (the solver's output)
Rule        — a domain constraint (fairness, legal limits, preferences)
Plan        — the whole problem: people + shifts + demand + rules
Schedule    — a valid set of assignments that satisfy the rules
```

Viewpoints: *People* (who), *Calendar* (when), *Rules* (what must hold).

Version-one scope: weekly rostering, one location, one role per shift,
fixed shift templates, no breaks.

## Primitives (from the `dsl-design` phase)

Paradigm: **declarative** — describe people, shifts, demand, rules; the
solver finds assignments.

Stdlib seeds: `exactly_one`, `at_most_k`, `no_overlap`, `min_rest_between`.

```python
class PersonId(Model): value: UUID
class RoleId(Model): value: UUID
class ShiftId(Model): value: UUID

class Person(Model):
    id: PersonId
    name: str
    roles: frozenset[RoleId]
    max_hours_per_week: PositiveInt = 40

class Role(Model):
    id: RoleId
    name: str

class Shift(Model):
    id: ShiftId
    day: date
    start: Hour
    end: Hour
    role: RoleId

class Demand(Model):
    day: date
    role: RoleId
    count: PositiveInt

class Rule(Model):
    kind: Literal["min_rest", "max_consecutive_days", "fair_distribution",
                  "person_availability", "role_eligibility"]
    # ...parameters discriminated by kind...

class Plan(Model):
    people: tuple[Person, ...]
    roles: tuple[Role, ...]
    shifts: tuple[Shift, ...]
    demand: tuple[Demand, ...]
    rules: tuple[Rule, ...]

class Assignment(Model):
    person: PersonId
    shift: ShiftId

class Schedule(Model):
    status: Literal["optimal", "feasible", "infeasible"]
    assignments: tuple[Assignment, ...]
```

Notes:
- `Person.roles` is a `frozenset[RoleId]`, not a set of names (identity
  discipline).
- `Rule` is a tagged union (see patterns: Constraints as first-class types).
- The solver never appears in any type.

## Implementation spine (from `dsl-implement`)

```python
def solve(plan: Plan, runtime: RuntimeConfig = RuntimeConfig()) -> Schedule:
    violations = validate(plan)            # structural + semantic passes
    if violations:
        raise DslError(violations)

    model, vars_ = lower_to_cp_sat(plan)   # domain -> library
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = runtime.time_limit_s
    status = solver.Solve(model)

    return lift_from_cp_sat(plan, vars_, solver, status)
```

Lowering is the one file that imports from `ortools.sat.python`. Lifting
translates the solver's IntVar values back into `Assignment` records.
Nothing else in the codebase knows CP-SAT exists.

## Validation approach (from `dsl-validate`)

- **Let an agent play**: give a fresh Claude the models and demand
  *"roster 5 nurses across a 7-day week, respect 11h rest between
  shifts, minimise weekends worked"*. If it reaches for `cp_model`
  imports, the DSL failed. If it produces a `Plan` directly, the DSL
  works.
- **Analyse usage**: which `Rule.kind`s get used; which never; which
  errors surface on agent-produced plans. Promote the frequent patterns
  into the stdlib.

## Copying this to a different library

The shape is reusable. For MILP, swap `cp_model` for `pulp` in
`lower` and `lift`; everything in `Plan` / `Schedule` / `Rule` stays
identical. For Z3, swap for `z3-solver` and map `Rule` kinds to Z3
constraints. The DSL — the part the agent sees — does not move.

For CP-SAT specifics, continue to [cp-sat-recipes.md](references/cp-sat-recipes.md).
