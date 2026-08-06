---
name: dsl
description: Orient and route when the user wants a thin Python DSL built over a complex library so LLM agents can drive it through Pydantic-typed, composable primitives. Use when the user references a library (or-tools, a cloud SDK, an optimiser, a workflow engine, etc.) and asks for a DSL, wrapper, abstraction layer, or "simple interface for agents". Loads the phase playbook that matches where the user is (analyse / design / implement / validate).
---

# Building a Python DSL for LLM agents

A DSL here means a narrow set of **Pydantic types** + **composable functions**
on top of an existing library. Not a parser, not a language workbench — just
the minimum vocabulary an agent needs to express subject matter correctly and
let the library do the heavy lifting.

## When this skill applies

The user gave you a library (URL or name) and a domain (shift planning, tax
calc, pipeline config, …) and wants "a simple interface" or "primitives" that
agents can compose. Signals:

- mentions of *Pydantic*, *composable*, *primitives*, *wrapper*, *DSL*, *agent-friendly*
- pointing at a complex library and asking to "make it usable"
- a domain that has its own vocabulary (shifts, constraints, roles, ...) that
  the library does not already speak in those terms

## Pipeline

Work in four phases. Each phase is its own skill; they auto-load on their
own descriptions when the conversation enters that phase, so you normally
do nothing except keep working — the right playbook arrives on its own.

1. **Analyse** the domain → `dsl-analyze`
   *Scope, vocabulary, what is constant vs variable, who uses the DSL.*

2. **Design** the abstractions → `dsl-design`
   *Which behavioural paradigm (declarative / functional / state-based /
   rule-based / imperative / dataflow / reactive), which patterns
   (types+instances, parametrisation, constraints, viewpoints, weak
   structure, …), which design dimensions matter most.*

3. **Implement** in Python → `dsl-implement`
   *Pydantic models, functional composition, constraint checks, binding to
   the underlying library. Avoid anti-patterns (don't go meta, no magic
   constants, no nested references).*

4. **Validate** → `dsl-validate`
   *Let an agent write a real program in the DSL. Observe where it stumbles.
   Revise vocabulary, tighten constraints, add standard-library shortcuts.*

A concrete worked example lives in `dsl-shift-planning` (or-tools CP-SAT).

## Why an *internal* Python DSL

Microsoft Research found that LLMs writing code against unfamiliar DSLs
start below 20% accuracy and "fabricate APIs, substitute concepts from
unrelated languages, conflate the DSL with visually similar syntactic
families." Their fix is injecting examples and schema.

Our fix is more structural: build the DSL as **internal Python** (Pydantic
models + functions). The model already knows Python and Pydantic from
training, so there is no syntax gap. The domain vocabulary is new, but
every primitive is a standard frozen `BaseModel` the model has seen
millions of times. You get the constraint surface of a DSL without the
training-data penalty of an external one.

## Core principle

The DSL is **thin**. Every concept in it must justify its token cost when an
agent reads the type list. If the library already says what you want clearly,
do not re-wrap it. If the agent keeps making the same mistake, add a
primitive or a constraint, not a comment.

See [workflow.md](references/workflow.md) for the end-to-end checklist across the four
phases.
