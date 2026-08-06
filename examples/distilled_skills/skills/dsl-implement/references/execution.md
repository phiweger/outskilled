# Binding to the underlying library

The DSL describes a program in domain terms; *something* has to execute it.
For a Python DSL, that something is a translation layer that takes
Pydantic models and drives the real library (or-tools, boto3, subprocess,
an HTTP API, …). Keep this layer small, obvious, and one-way.

## The one entry point

```python
def solve(plan: Plan) -> Schedule: ...
def compile(spec: Spec) -> Artifact: ...
def run(workflow: Workflow) -> Result: ...
```

One name — `solve`, `compile`, or `run` — that matches what the domain
calls the action. No optional keyword arguments for "debug mode",
"verbose", "strict"; add those as fields on `Plan` if they matter to the
subject matter, otherwise keep them internal.

## Shape of the binding

Four steps, always in this order:

1. **Validate** — run the analysis passes from `constraints.md` and refuse
   to proceed on violations. A partial solution from a broken input is
   worse than a clear error.
2. **Lower** — translate each Pydantic primitive to library objects.
   Isolate this in `lower.py` or similar. No domain logic, no validation,
   no clever transforms.
3. **Invoke** — call the library. This is the only place library symbols
   should appear.
4. **Lift** — take the library's result and produce a Pydantic
   `Schedule` / `Result`. The returned type must be DSL types, never
   library types.

```python
def solve(plan: Plan) -> Schedule:
    violations = validate(plan)
    if violations:
        raise DslError(violations)

    m, vars_ = lower_to_cp_sat(plan)
    solver = cp_model.CpSolver()
    status = solver.Solve(m)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return Schedule(status="infeasible", assignments=())

    return lift_from_cp_sat(plan, vars_, solver)
```

The result type — `Schedule` — never exposes `cp_model.IntVar`,
`solver`, or any library class. Once the binding layer returns, the rest
of the codebase sees only Pydantic.

## Never leak the library

If a library object crosses the boundary in either direction outside the
binding module, the DSL is no longer a DSL; it is a wrapper. Specifically:

- DSL functions do not take library objects as arguments.
- DSL return types contain no library objects.
- Agents writing DSL programs never import from the underlying library.
- Error messages from the library are caught and re-raised as domain
  errors (`InfeasibleError`, `ModelTooLargeError`).

## The escape hatch

For the 10-20% of cases a complete DSL cannot cover, provide a named,
explicit escape to the library — but scope it narrowly:

```python
class RawConstraint(Model):
    """Drop-down to raw library constraints. Use only when the DSL
    cannot express the needed constraint and you have documented why.
    """
    description: str                 # human-readable purpose
    apply: Callable[[Any], None]     # runs inside the binding layer

class Plan(Model):
    shifts: tuple[Shift, ...]
    raw: tuple[RawConstraint, ...] = ()
```

The `description` field is not cosmetic — it is the audit trail. Every
raw constraint that stays in the codebase for more than a release is a
candidate for promotion to a first-class primitive.

## Performance concerns stay below the line

The DSL does not talk about hashmap vs btree, thread pool size, or
solver tuning parameters. Those belong in the binding layer or a
`RuntimeConfig` kept strictly separate from the domain model:

```python
class RuntimeConfig(Model):
    time_limit_s: float = 60.0
    num_workers: int = 1

def solve(plan: Plan, runtime: RuntimeConfig = RuntimeConfig()) -> Schedule: ...
```

Agents should rarely see `RuntimeConfig`; it is an operator concern.

## Error taxonomy

Three categories of failure, each its own exception type:

- **DslError** — the input violates the DSL contract (validation failed).
  Fixable by fixing the program.
- **InfeasibleError** — the input is a valid DSL program but has no
  solution. Fixable by relaxing the domain or the data.
- **RuntimeError** — the library or runtime misbehaved. Not the agent's
  fault; retryable.

Agents can act differently on each: fix the input, loosen the spec, retry.
A single opaque exception forces them to guess.

## Testing the binding

Two levels:

- **Translation tests**: build a Pydantic model, call `lower`, assert the
  resulting library structure. These are fast.
- **Round-trip tests**: build a Pydantic model, call `solve`, assert on
  the returned `Schedule`. A handful of these are enough to pin the
  integration.

Do not test "the solver" — that is the library's job.

## One-line summary

One named entry point; validate → lower → invoke → lift; library symbols
never cross the boundary; `RawConstraint` is the visible escape hatch;
errors are typed by who can fix them.
