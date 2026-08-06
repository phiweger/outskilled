# Derivation

How `skills/` was produced, in enough detail to repeat on other
material. The three prompts below are the actual ones used, verbatim
and unedited — including their typos and run-on sentences, because
the lesson is partly that this does not require careful prompt
engineering.

## Setup

The two books sat in a local `sources/` directory that was never
committed (see [SOURCES.md](SOURCES.md)). The agent had filesystem
read access to them and nothing else. Total input: ~1,300 pages
across four PDFs.

## Prompt 1 — build the tree

> llms/ agents benefit from DSLs, which abstract code libraries/ ...
> complexities and give the models simple and composable primitives
> to work with. we want to create a skill set of the material in
> sources/; the skill set should be used when we for example give
> commands like: https://github.com/google/or-tools we need a python
> DSL (syntactic sugar) over this library for the purpose of llms
> using the underlying mechanics to do shift planning. "using" here
> means having a simple set of primitives that are self-documenting
> and composable to limit the complexity and make "the work" thus
> easier to do/ take up less space in the context. consider
> functional programming, using pydantic to enforce data types
> (persons, constraints, slots, ...) -- what are skills? this is a
> "skill" -- \[skill docs] \[skill guide PDF] \[best practices]
> \[mgechev/skills-best-practices] -- add a section to the README on
> skills linking these sources AND structure the current prompt as a
> skill collection. skills are meant to keep the instructions
> injected into the prompt minimal (we have a system for this, no
> need to implement in this library, only skill tree needed) so as to
> not "confuse" the models. they are hierarchical and subskills are
> typically structured along something akin to the job stories/ real
> life skills/ use cases we discussed above -- create the skill tree,
> after going through all the material (you likely have to read in
> chunks because these are books)

Three things in that prompt did the work:

1. **A concrete target task** ("or-tools, shift planning") rather
   than "summarise these books". The task decides what is worth
   extracting; without it you get a book report.
2. **The output format named up front** — a skill tree, with the
   loading model explained. The agent shapes its reading around what
   it has to produce.
3. **Permission to read in chunks.** At 1,300 pages this is not
   optional. The agent read chapter ranges, wrote notes, and only
   drafted skills once a phase's material was covered.

## Prompt 2 — write it up

> review your work, write a detailed README.md of the content of this
> repo/ the skills/ the sources and then write a 1000 work blog post
> about knowledge destillation into skills and DSLs for llms (we
> combine two themes, extracting domain expertise into skills --
> include references -- and doing this for DSLs because LLMs need
> constraints, and DSLs over complex domains are a nice way to have
> them interact in these domains

Writing the README forced the mapping in
[SOURCES.md](SOURCES.md) to exist. Being unable to state which
chapter produced which file is a reliable signal that a file was
written from prior knowledge rather than from the source.

## Prompt 3 — review again

> ok now review the skills again, satisfied?

A second pass with no new instruction. This is where the
`dsl-implement/references/anti-patterns.md` file came from: reviewing
the draft surfaced recurring failure modes that were implicit across
several files and worth naming in one place.

## What we would do differently

- **Check the citations at the end.** Every "see chapter N" claim
  should be re-read against the source once the skill is written.
  Reading order and writing order diverge, and attributions drift.
- **Write the worked example earlier.** `dsl-shift-planning` exists
  to prove the other five skills land somewhere. Building it sooner
  would have caught vocabulary that sounded good in the abstract and
  did not survive contact with a real solver.
- **Keep the reading notes.** They were discarded. They are the
  actual audit trail between source and skill, and reconstructing the
  mapping afterwards is harder than keeping it as you go.

## Cost

An afternoon of agent time, plus the reading. That number is easy to
misread — see [BLOG.md](BLOG.md) for what it does and does not buy.
