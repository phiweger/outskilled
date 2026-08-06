---
name: dsl-analyze
description: Domain-analysis phase of building a Python DSL. Use when starting a new DSL (before any code is written), when the scope or vocabulary is unclear, when the user asks "what should be in this DSL" or "am I modelling the right thing", or when an existing DSL is drifting because the domain is not well understood. Produces the list of primitives, viewpoints, and version-one scope for the design phase.
---

# Domain analysis

Distilled from Voelter, *How to Understand Almost Anything* (HTUAA), chapters
2–4. Three movements: **collecting**, **thinking**, **validating**.

## Why it comes first

A DSL is only as good as the domain model under it. If you start coding
before you understand the domain, every abstraction will have to be retrofit
and the agent using the DSL will meet an inconsistent vocabulary. The cost of
a bad domain model is paid every time anyone reads a program in the DSL.

## Work products of this phase

1. A short **glossary** — the nouns and verbs the domain actually uses.
2. A list of **viewpoints** — orthogonal concerns that should stay separate
   (data structure vs business rules vs UI vs persistence, etc.).
3. A **scope statement** — what's in, what's out, and why.
4. A **version-one subset** — a small slice you can implement end-to-end
   within days, not weeks.

## How to run it

- **Collect** the vocabulary. Read what's there, then talk to a real user.
  See [collecting.md](references/collecting.md).
- **Think** about what the abstractions should be. Aggressively remove cruft.
  Prefer declaration over implementation. See [thinking.md](references/thinking.md).
- **Validate** by writing a real example in your draft vocabulary and watching
  a user read it. See [validating.md](references/validating.md).

## When to leave this phase

When you can write a three-paragraph description of the domain, using only
its own terms, and the subject-matter expert nods. Not before. If the library
in question is well-known (or-tools, a cloud SDK, a workflow engine) you can skim-read its
concepts first, but treat the *domain* and the *library* as different things:
the library is one way to execute the domain, not the domain itself.

## Connection to the other phases

- The glossary becomes the Pydantic field/type names in `dsl-implement`.
- Each viewpoint becomes either a separate module or a separate Pydantic
  model family in `dsl-design`.
- The version-one subset is the scope of the first `dsl-validate` iteration.
