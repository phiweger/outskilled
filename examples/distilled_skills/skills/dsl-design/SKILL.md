---
name: dsl-design
description: Design phase of building a Python DSL — deciding the abstraction primitives, behavioural paradigm, and design trade-offs before any code is written. Use after dsl-analyze has produced a glossary and version-one scope, or when an existing DSL needs a new major abstraction added. Covers the seven design dimensions, the core behavioural paradigms, and a pattern catalogue drawn from Voelter's DSL Engineering and HTUAA ch 6.
---

# Designing the abstractions

You have a glossary, viewpoints, and a scope. Now decide the shape of the
DSL before you write Pydantic classes. Three questions to answer, in order:

1. **Which behavioural paradigm(s)** fit the domain?
   *Declarative data + constraints? Functional pipeline? State machine?
   Imperative steps? Rule-based?* → [paradigms.md](references/paradigms.md)

2. **Which abstraction patterns** do you need?
   *Types + instances, parametrisation, specialisation, constraints,
   viewpoints, annotations, layers, weak structure, standard library, …*
   → [patterns.md](references/patterns.md) — a catalogue of ~20 patterns from HTUAA
   ch 6, translated to Python.

3. **How to set each design dimension**?
   *Expressivity vs coverage, separation of concerns, completeness,
   modularity, concrete syntax.* → [dimensions.md](references/dimensions.md)

## A small number of strong defaults

For most LLM-agent-facing DSLs over a complex library, the defaults are:

- **Paradigm**: declarative structure + one behavioural facet (usually
  functional pipeline or state-based), with the underlying library hidden.
- **Pattern set (must-have)**: Types + Instances, Constraints, Standard
  Library.
- **Pattern set (add as needed)**: Parametrisation, Taxonomies,
  Composition-vs-Reference discipline, a handful of Derived Properties.
- **Avoid until proven necessary**: Specialisation (inheritance),
  user-defined types ("going meta"), multi-level constraint layering,
  open-world extension.

Divergence from these defaults should be a deliberate choice, not a drift.

## The Bottom-up Abstraction rule

Prefer **weak structure** at first — a handful of very generic primitives
(expressions, records, functions) — then promote recurring idioms to
first-class abstractions **only when** a concrete program needs them.
Top-down abstraction guesses, bottom-up responds to real evidence. This
is the most important meta-rule in this phase.

## Exit criteria

- A list of ~5-15 primitives with names, relationships, and paradigm.
- For each design dimension, a written decision.
- One representative program sketched as types + values on paper, which
  reads naturally to the subject-matter expert.

Hand off to `dsl-implement`.
