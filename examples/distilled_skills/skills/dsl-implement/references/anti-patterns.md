# Anti-patterns

Read this file *before* you start implementing and *after* each review.
Every item here comes from a real project where it cost weeks. The rules
are short; the reasons matter.

## 1. Don't go meta

Do not build a DSL that lets users define their own types, constraints,
or language constructs beyond what Pydantic naturally allows. Meta is fun
to build and poison to adopt.

**Acceptable upper limit** for subject-matter experts (and agents):
user-defined data records with primitive fields, user-defined expression
formulas, and user-defined derived values. Anything above that (custom
type systems, custom syntax, macro-like abstractions), you provide.

**Why**: every meta level doubles the mental model. A rule that says
"this field must be an int between 0 and 100" is simple; a rule-writing
sub-language that lets users express that themselves is a research
project.

## 2. Don't expose the library's concepts in the DSL's type list

If an agent can see `CpModel`, `IntVar`, `NewBoolVar`, `Solver` in the
DSL's public surface, the DSL has failed. The entire point was to make
the library disappear behind domain terms.

Symptoms:
- a DSL function takes `solver: CpSolver` as a parameter
- a Pydantic model has a `cp_var: IntVar` field
- an example imports from `ortools.sat.python`

Fix: move every such usage behind the binding layer (see [execution.md](execution.md)).

## 3. Don't use names as identities

Renames are the most common change and silently break everything that
references by name. Every primitive that anyone else references gets an
explicit `id` field, and references store the id, not the name.

```python
# wrong
class Role(Model):
    name: str                     # and things reference it by name

# right
class Role(Model):
    id: RoleId = Field(default_factory=RoleId.new)
    name: str                     # for display
```

## 4. Don't use magic numbers or voodoo constants

Every numeric default needs a named constant with a comment saying *why*
that value. "Works most of the time" is not a reason.

```python
# bad
TIMEOUT = 47

# good
# CP-SAT runs hit diminishing returns past ~60s for the roster sizes
# we see; raise via RuntimeConfig if a customer has a larger estate.
DEFAULT_SOLVER_TIMEOUT_S = 60
```

## 5. Don't add premature inheritance

The first `class XShift(Shift)` costs nothing. The second one costs a
refactor. The third one costs a fork. Start with a discriminator field
(`kind: Literal[...]`) and a factory function; only subclass when a
subtype genuinely has fields the general type does not.

**The one exception**: an expression AST (or any algebraic data type) is
a sum of cases that share a common abstract parent. There, subclassing is
the right encoding — each case carries its own fields, and pattern-matching
(or Pydantic's tagged unions via a `kind` discriminator) dispatches on the
type. This is not object-oriented inheritance in the usual sense; it is
ADT encoding. Domain-model hierarchies (Shift / NightShift / DayShift) are
not ADTs; parametrise those.

## 6. Don't require the user to construct option types by hand

`Optional[T] = None` is fine. Forcing `Option[T]` with explicit `Some` /
`None` wrappers is not — every user (and every agent) forgets, and you
accumulate a shadow type system nobody wanted. See HTUAA's observation:
nobody used the `opt<number>` types; they all used `number` with a magic
`none` value. Meet users where they are.

## 7. Don't chain deep references across files

Progressive-disclosure advice: in a SKILL.md, all reference files should
link directly, not through other reference files. Same in code: a module
that says "see helpers.py" which says "see more_helpers.py" guarantees
that the agent reads only the first one.

## 8. Don't mix viewpoints in a single model

If one Pydantic model has *data*, *persistence hints*, *UI annotations*,
and *business rules* on it, you have merged four viewpoints. Splitting
later is painful. When in doubt, split now; merge only under pressure.

## 9. Don't use operator overloading for the general case

`field("x") > 10` is clever and breaks Python semantics in ways that bite
later (`if expr:`, `expr in [...]`, `hash(expr)`). Use ordinary
function calls (`gt(field("x"), lit(10))`) for the general expression
DSL. Reserve operator overloading for narrow, visible sub-languages where
the surprise is a feature.

## 10. Don't rely on `__repr__` to describe programs

Write a dedicated `to_prose(model) -> str` or `to_canonical(model) -> str`
for human-readable output. Pydantic's default `repr` is for debugging, not
for agent-consumable output.

## 11. Don't catch broad exceptions in the binding layer

If the library raises, wrap it into a typed domain error (`DslError`,
`InfeasibleError`, `RuntimeError`; see `execution.md`). A bare
`except Exception` swallows the one piece of information the agent needs
to correct its input.

## 12. Don't add options "for future flexibility"

Add a field when the third real example needs it. Not before. Options
that exist for nobody's benefit are the most expensive kind of code.

## 13. Don't skip the stdlib

Every time you see the same pattern in three real examples, extract it
into the standard library. The DSL grows by accretion of small helpers
much more than by new primitives. Agents will find the helper faster
than they will compose the pattern from scratch.

## 14. Don't write one-shot setters

`plan.add_shift(s)` (mutating) is cheaper to write than
`plan.with_shift(s) -> Plan` (functional). The second makes every step
inspectable, reversible, and thread-safe, at the cost of allocation no
agent will notice. Always functional.

## 15. Don't let error messages be opaque

See `constraints.md` on error messages. Bad errors double the agent's
iteration count.
