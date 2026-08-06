# Abstraction pattern catalogue

Distilled from Voelter, *HTUAA* ch 6 *Abstracting*. Each pattern is a tool;
use the ones the domain asks for, ignore the rest. Roughly grouped from
"almost always" to "use with caution".

## Almost always useful

### Modularisation
Split a model into smaller parts, each with one responsibility.
**Goal**: high cohesion, low coupling.
**Python**: each Pydantic model is a module; a package per viewpoint.
**Red flag**: a model file you cannot fit on a screen.

### Types and Instances
Users of the DSL instantiate types you defined. `Shift(start=8, end=16)`
creates an instance of type `Shift`.
**Rule**: instances hold values; types hold names and shapes.
**Extension**: let *programs* define reusable sub-types too (e.g.
`MorningShift = Shift.with_defaults(start=6, end=14)`) when the same
configuration recurs. Do this with `partial` or classmethod factories,
not subclassing, unless subtyping is meaningful.

### Parametrisation
Expose variation points as parameters rather than creating subtypes.
A black dog is a `Dog(color="black")`, not a `BlackDog`.
**Python**: fields with defaults beat inheritance.
**When parametrisation fails**: when the variation includes behaviour, not
just data → consider Specialisation carefully, or pass a function.

### Constraints
Boolean checks over the model beyond structural typing (e.g. "names are
unique", "tyres=sports requires engine=turbo"). Two flavours:
- **Reactive**: computed after the user writes the model; shown as errors.
- **Preemptive**: prevent invalid states at construction time (enum fields).
**Python**: Pydantic `@model_validator` for reactive; narrow field types
(`Literal["a","b"]`) for preemptive.
**Rule**: preemptive if users should not wonder why the option is absent;
reactive if the reason needs an explanation.

### Standard Library
Build common idioms as library functions in the DSL itself. This is where
the DSL grows without new primitives. See `dimensions.md §7`.

### Composition vs Reference
For every relationship, decide which:
- **Composition** — B is part of A, dies with A, 1-to-exactly-one-owner
  (an order item belongs to one order).
- **Reference** — B is referred to, lives independently (an order item
  references a product; many items can reference the same product).
Get this wrong and you paper over real semantics with tree-vs-graph bugs.
**Python**: nested Pydantic models = composition; UUID + lookup = reference.

### Naming, Identity, References
Names are not identities. Keep an identity field (`id: UUID`) separate
from the human name. Renames and moves should never break references.
**Rule of thumb**: references store `id`, UIs show `name`, and keep both.

### About Nothing
Pick one way to say "absent" and stick with it. `Optional[X]` with `None`
is fine if the domain has a single notion of absent. If "unknown",
"not-applicable", and "zero" are all different, model them explicitly.
**Trap**: expecting users to wrap values in an Option type voluntarily.
They won't. Default to `None` + explicit validators.

## Use when the domain asks for it

### Encapsulation
Hide the internals of a module from other modules so internals can change
freely.
**Python**: `_private` fields, module-level functions, `__all__`.
**Rule**: expose the contract, not the structure.

### Contracts
Pre- and post-conditions on operations; invariants on data; ordering
protocols on interfaces.
**Python**: Pydantic validators for invariants; runtime `assert` or
decorators for pre/post; for ordering, a state machine.
**Good for**: module boundaries where different teams integrate.

### Decoupling
Separate time, data structures, or data content between modules.
**Python**: async queues for time; message classes for structure;
anti-corruption layers for content.

### Viewpoints
Separate orthogonal concerns into separately-editable artefacts.
**Python**: different Pydantic hierarchies, each a package. Cross-link
by identity (not containment).
See `dimensions.md §3`.

### Annotations
Attach cross-cutting metadata (docs, traces, issue links) to any element
without polluting the main structure.
**Python**: `Annotated[T, Meta(...)]`, separate side-table dict keyed by
element id, or a `meta: dict[str, Any]` escape hatch on the base class.

### Layers
Stack lower-level primitives under higher-level ones. The 80% convenient
layer; the 20% powerful fallback layer.
**Python**: `core.py` (primitives) / `helpers.py` (helpers) with
`helpers` built on `core`, never the other way round.

### Hierarchical Decomposition
Modules that contain instances of other modules; structure is a tree of
components that expose contracts.
**Python**: Pydantic models that contain lists of other Pydantic models;
each exposes a clean interface.

### Taxonomies
Add a classification dimension orthogonal to the structural type. E.g.
`int[0..7000]` is a type; `crankshaft_rpm` is a taxonomy term carrying
semantic meaning.
**Python**: `Annotated[int, TaxonomyTerm("crankshaft_rpm")]`, or a
`kind: Literal[...]` field + runtime compatibility checks.
**Use when**: names alone cannot enforce the semantics the domain cares
about.

### Derived Properties
Values the runtime can compute from the model (types from expressions,
physical units, data-flow graphs). Keep the input model free of them; a
separate computed view carries the derived info.
**Python**: `@computed_field` or standalone analysis functions.

### Weak Structure
Very generic primitives (`Expr`, `Record`, `Function`) plus constraints
for correctness. Composable in arbitrary ways; handle correctness with
checks rather than with narrow types.
**Python**: a minimal expression AST with wide composition and a
validator pass. Contrast with Strong Structure: many narrow types. Both
are valid; Weak Structure fits evolving domains.

### Declaration over Implementation
Say *what*, not *how*, wherever possible. `sum(list)` beats
`for x in list: total += x`.
**Rule**: if the ordering / iteration in your code is not domain-meaningful,
it is over-specification.

### Bottom-up Abstraction
Start with Weak Structure. Promote an idiom to a first-class abstraction
*only* when three real programs suffer without it. This is the single most
important meta-pattern for DSL growth.

## Use with caution

### Specialisation (inheritance)
Use when the general type is incomplete (has abstract "holes") and
subtypes fill them. Do not use for data variation (use Parametrisation).
**Rule**: prefer composition over inheritance, and parametrisation over
both.

### Intra-Model Crosscheck
State a property, have an analysis prove/disprove it (invariants, model
checking). Powerful; expensive to implement. Usually involves delegating
to an external tool (Z3, a model checker).
**Python**: encode properties as constraints passed to the solver; let the
solver report infeasibility.

### Open vs Closed World
Closed world — fixed, small set of valid combinations. Open world — users
can extend (add enum literals, new types). Open world is more flexible
*and* harder to reason about.
**Default**: closed world. Open up one attribute at a time when a concrete
need appears.

### Prescription vs Inference
Make types explicit (prescription) vs derive them (inference).
**Rule**: prescribe at boundaries (contracts, module exports); infer inside
implementations.

### Execution Paradigms
See `paradigms.md`. Pick one, don't invent one.

### Versioning
If the DSL will outlive a single version of the domain (tax law changes
yearly, pension rules evolve), model versions explicitly — not with git
alone. Support "valid-from / valid-to" on rules; represent variants as
deltas against a base, not as full copies.

## Avoid

### (Don't) Go Meta
Do not let users of the DSL define their own types, their own
constraints, or — at the extreme — their own language. Meta is fun to
build and poison to adopt. The upper limit of what subject-matter
experts (and agents) tolerate is: user-defined data structures with
primitive fields, user-defined constraint expressions, and user-defined
derived values. Everything above that, you provide.
