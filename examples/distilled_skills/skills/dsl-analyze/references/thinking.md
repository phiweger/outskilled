# Thinking

You have a glossary, some examples, and open questions. Now decide what goes
into the DSL, what stays out, and at what abstraction level.

## Bound the domain

A DSL gets worse, not better, the more it covers. Pick the smallest domain
whose programs are worth writing down formally. Two tests:

- **Is there a program worth executing?** If the output is only a document
  humans will read, a template engine is cheaper than a DSL.
- **Can a non-programmer plausibly read it?** If not, you have not raised
  the abstraction level enough.

## Depth of the solution

Draw the layers from the library up to the domain. For each layer, ask
"does the user (agent) ever see this?" If no, it is an implementation detail
and should live below the DSL. If yes, it is part of the DSL and needs a
first-class name.

## Remove cruft

Everything that is *how* and not *what* is cruft. A few knives to use:

- Replace loops with comprehensions (`sum(t.distance for t in trips)` not
  `for t in trips: total += t.distance`). Declarative beats imperative when
  the ordering is not semantically meaningful.
- Collapse five parameters into one named context object when they always
  travel together.
- Remove the options nobody ever chooses. If every real example passes
  `strict=True`, `strict` is not a parameter; it is the behaviour.

## Abstraction level

Pick the level where the **domain user's sentence** translates directly into
**one line of DSL**. Higher than that and the DSL omits things the user
cared about; lower and the DSL is just the library with different syntax.

Watch for the symmetric failure modes:
- *Too abstract*: the expression `employee.trips[month].segments.distance.sum`
  reads as "one thing" to you but the user sees it as "magic". Drop to a more
  explicit form.
- *Too concrete*: the DSL program is longer than the natural-language
  description of the same thing. Rare in practice; more common is too
  abstract.

## Viewpoints

Separate concerns into viewpoints when any of these hold:

- they have different lifecycles (data vs persistence vs UI)
- they are specified by different people
- one can be varied without affecting the other
- some tools work with only one of them (e.g. run analyses on the data
  viewpoint alone)

Otherwise keep them together. Viewpoints split unnecessarily are pure cost.

## Version one

Aim for a version one that:
- covers the most frequent 60-80% of examples, not all of them
- has a clear escape hatch to the raw library for the remaining 20-40%
- you can hand-implement on paper before writing code

If version one looks big, halve it. The real constraints only show up once
an agent actually tries to write a program in it.

## Handoff to design

Output of Thinking:

- final glossary (trimmed of cruft)
- finalised viewpoints
- version-one scope
- a list of the abstraction *patterns* you will probably need (types +
  instances? constraints? a standard library of reusable primitives? a
  taxonomy of semantic types?). The design-phase skill will pick from
  these.
