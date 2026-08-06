# CP-SAT translation recipes

Concrete `lower_to_cp_sat` fragments for the `Plan` → CP-SAT mapping. Each
recipe shows the domain primitive, the library variables it spawns, and
the constraint that enforces its meaning.

These snippets assume `from ortools.sat.python import cp_model` and a
pre-built `PlanIndex` helper that provides `people_for_role(rid)`,
`shifts_by_day(d)`, etc. Not production code; a pattern bank.

## The core variable: `x[person, shift]`

```python
def lower_to_cp_sat(plan: Plan) -> tuple[cp_model.CpModel, Vars]:
    m = cp_model.CpModel()
    x = {
        (p.id, s.id): m.NewBoolVar(f"x_{p.id}_{s.id}")
        for p in plan.people for s in plan.shifts
    }
    # ...
    return m, Vars(x=x)
```

Every subsequent constraint is a linear combination over these `x`
booleans. Agents never see this mapping; it lives in the binding layer.

## Demand: exactly N per (day, role)

From `Demand(day, role, count)`:

```python
for d in plan.demand:
    relevant = [
        x[p.id, s.id]
        for s in plan.shifts if s.day == d.day and s.role == d.role
        for p in plan.people if s.role in p.roles
    ]
    m.Add(sum(relevant) == d.count)
```

## Role eligibility

From `Person.roles`:

```python
for p in plan.people:
    for s in plan.shifts:
        if s.role not in p.roles:
            m.Add(x[p.id, s.id] == 0)
```

## No overlap per person

Two shifts overlap if their time ranges intersect on the same day.

```python
for p in plan.people:
    for d in days(plan):
        day_shifts = [s for s in plan.shifts if s.day == d]
        for a, b in itertools.combinations(day_shifts, 2):
            if overlaps(a, b):
                m.Add(x[p.id, a.id] + x[p.id, b.id] <= 1)
```

A tighter formulation for many shifts: sort by start, use an
`AddNoOverlap` with interval variables. Optimise only when the naive
version hurts.

## Minimum rest between shifts

From `Rule(kind="min_rest", hours=11)`:

```python
for p in plan.people:
    pairs = rest_violating_pairs(plan.shifts, rest_hours=11)
    for a, b in pairs:
        m.Add(x[p.id, a.id] + x[p.id, b.id] <= 1)
```

## Max consecutive working days

From `Rule(kind="max_consecutive_days", n=6)`:

```python
for p in plan.people:
    for window in sliding_day_windows(plan, size=7):        # n+1
        # "at least one day off in every 7-day window"
        m.Add(sum(worked_on(p, d, x, plan) for d in window) <= 6)
```

Where `worked_on(p, d, x, plan)` is `sum(x[p.id, s.id] for s in plan.shifts if s.day == d)`.

## Max hours per week

```python
for p in plan.people:
    m.Add(
        sum(hours_of(s) * x[p.id, s.id] for s in plan.shifts)
        <= p.max_hours_per_week
    )
```

## Fairness (balanced weekend distribution)

Soft constraint, minimised in the objective:

```python
weekend_counts = {
    p.id: sum(x[p.id, s.id] for s in plan.shifts if is_weekend(s.day))
    for p in plan.people
}
max_wknd = m.NewIntVar(0, len(plan.shifts), "max_wknd")
min_wknd = m.NewIntVar(0, len(plan.shifts), "min_wknd")
for c in weekend_counts.values():
    m.Add(c <= max_wknd)
    m.Add(c >= min_wknd)
m.Minimize(max_wknd - min_wknd)
```

## Person availability

From `Rule(kind="person_availability", person, unavailable_days)`:

```python
for p, days in availability(plan):
    for s in plan.shifts:
        if s.day in days:
            m.Add(x[p.id, s.id] == 0)
```

## Lifting the solution

```python
def lift_from_cp_sat(plan: Plan, vars_: Vars, solver: cp_model.CpSolver,
                     status: int) -> Schedule:
    if status == cp_model.OPTIMAL:
        schedule_status = "optimal"
    elif status == cp_model.FEASIBLE:
        schedule_status = "feasible"
    else:
        return Schedule(status="infeasible", assignments=())

    assignments = tuple(
        Assignment(person=pid, shift=sid)
        for (pid, sid), var in vars_.x.items()
        if solver.Value(var) == 1
    )
    return Schedule(status=schedule_status, assignments=assignments)
```

The result is pure DSL types. Anything downstream that displays, exports,
or modifies the schedule works on `Schedule`, never on the solver.

## Extension points (by `Rule.kind`)

Each new rule kind adds one `elif` branch in the dispatch:

```python
def apply_rule(m: cp_model.CpModel, rule: Rule, ctx: LowerCtx) -> None:
    match rule.kind:
        case "min_rest":              apply_min_rest(m, rule, ctx)
        case "max_consecutive_days":  apply_max_consecutive(m, rule, ctx)
        case "fair_distribution":     apply_fairness(m, rule, ctx)
        case "person_availability":   apply_availability(m, rule, ctx)
        case "role_eligibility":      pass   # handled by the variable mask
```

New domain rules are added in two places: a new `Literal` in `Rule.kind`
and a new `apply_*` function here. Agents never touch this file.

## Soft vs hard constraints

Make the split explicit in the `Rule`:

```python
class Rule(Model):
    kind: Literal[...]
    enforcement: Literal["hard", "soft"] = "hard"
    weight: int = 1                    # only consulted when soft
```

Soft rules contribute to the objective via slack variables; hard rules
are added with `m.Add(...)` directly. The dispatch above generalises to
`apply_hard` and `apply_soft` paths.

## What not to put here

- Solver tuning (timeout, workers, search strategy) — that is
  `RuntimeConfig`, not a recipe.
- Pre-processing tricks specific to one dataset — those live in the
  domain-specific extension package, not the core.
- New primitives — anything that is not a direct translation of an
  existing `Plan` element belongs back in the design phase.
