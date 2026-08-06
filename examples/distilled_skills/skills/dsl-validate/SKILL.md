---
name: dsl-validate
description: Validation phase of a Python DSL — letting an agent (or a subject-matter expert) write real programs in the DSL, observing where they stumble, and feeding changes back into design and implementation. Use after dsl-implement has produced a working version one, before any release, and at least once per major primitive added later. The goal is to find friction, not to prove correctness.
---

# Validation

Correctness tests (pytest, round-trips) prove the code *works*. Validation
proves the DSL is *usable* for the people or agents that will write
programs in it. Do both, but validate first — a "correct" DSL nobody can
write in is worse than a buggy one that people naturally reach for.

## Four low-cost checks

### 1. Let an agent play

Give a fresh LLM instance the Pydantic models, a one-paragraph domain
description, and a concrete task (*"build a weekly roster for the
following staff and demand"*). Do not paste examples on the first run —
you are testing whether names alone are sufficient. Watch:

- does it find the primitives without being told? Good names work.
- does it invent a concept the DSL does not have? Missing primitive.
- does it reach for the raw library? Escape hatch is too visible, or
  coverage is insufficient for this case.
- does it ask for clarification? The domain or the errors are unclear.

Budget: 30 minutes and one task per iteration.

### 1b. Seed with 3-5 annotated examples

Once you know where the agent struggles, add **3-5 high-quality,
commented examples** to the DSL's module docstring or a companion
`examples.py`. Microsoft Research found this single intervention moves
LLM accuracy from under 20% to ~85% on unfamiliar DSLs. Each example
should:

- cover one realistic scenario end-to-end (input → `solve` → output)
- annotate *why* each choice was made ("`min_rest` is a legal
  requirement, not a preference — make it hard, not soft")
- use only DSL types, never the underlying library

These examples are also the first candidates for the standard library:
if every example writes the same three-line pattern, promote it to a
helper function.

### 2. Implement a real example

Pick a scenario from the `dsl-analyze` phase's collection. Re-implement
it in the DSL yourself, noting every place you had to think. Friction
points are feedback, not failures.

Common friction signals:
- naming: the code says `Rule` but you kept wanting to type `Policy`.
- shape: a single logical thing takes three separate primitives.
- default: the same boilerplate appears in every program.

Each signal is a candidate for a stdlib addition or a rename.

### 3. Conceptual review

Go through the primitives one by one and check the invariants the
`dsl-analyze` skill surfaces during its validating step:

- one responsibility per type
- names from the domain, not the library
- composition vs reference decided consistently
- "nothing" handled uniformly
- no two primitives that could be merged (or one that should be split)

Do this at every major version.

### 4. Analyse usage

Once agents are actually using the DSL, the usage data tells you what the
next version should do. Count:

- which primitives appear most (candidates for deeper helpers)
- which appear never (candidates for removal)
- which errors fire most (candidates for preemptive prevention)
- which are followed by a "fix-up" edit (the first version of the code
  was wrong; figure out why)

## What to *not* do

- **Don't defend the DSL.** If the agent or expert struggles, the DSL is
  at fault, not them. Your job is to fix the DSL, not to explain why it
  was reasonable.
- **Don't add optional flags to paper over friction.** Each flag doubles
  the surface. Either fix the underlying primitive or rename it so the
  default behaviour is obvious.
- **Don't wait for a big release.** Small, frequent iterations beat large
  redesigns. The DSL is a product; ship vN, watch, ship vN+1.

## The compiler-validator loop

For agent-facing DSLs the most powerful feedback mechanism is automatic:

```
agent writes Plan  →  validate(plan)  →  errors?  →  agent fixes  →  retry
                                           |
                                           no errors → solve(plan) → result
```

This is the same generate → validate → feed-errors-back → retry loop that
Microsoft's DSL-Copilot project uses. It works because the DSL's error
messages are specific enough for the agent to self-correct (see the
`dsl-implement` skill on error messages). If the loop takes more than two
retries on a routine task, the errors are too vague or the DSL is
under-designed.

## The iteration cadence

A healthy rhythm:

```
design change  ->  implement  ->  validate on 1 real scenario  ->  record friction
                                           |
                                           v
                              design or stdlib update
```

Each cycle is days, not weeks. The DSL converges quickly when iterations
are cheap; it ossifies when they are expensive.

## Exit criterion for the whole project

The DSL is "done" for version one when two unrelated agents, given the
same task and only the primitive names, produce equivalent programs
without coaching. That is when the vocabulary is doing its job — the
surface is small enough to learn fast, specific enough to avoid
ambiguity, and broad enough to cover the scope.

Then pick the next scope slice and repeat the four phases.
