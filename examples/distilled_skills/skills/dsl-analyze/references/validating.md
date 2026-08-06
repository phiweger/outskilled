# Validating

Find out whether your draft vocabulary survives contact with a real program.
Do this **before** you commit to implementation, and again after every
non-trivial design change.

## Let users play

Give a subject-matter expert (or, for an agent-facing DSL, a fresh LLM
instance) a short written description of the domain and ask them to
describe a real scenario using the draft vocabulary. Do not coach. Watch
for:

- words they reach for that are not in the glossary → missing abstraction
- concepts they assemble from three primitives that really want one →
  missing shortcut (candidate for the standard library)
- concepts they never use → probably cruft, delete

## Rephrase in the language

Take three real-world examples and rewrite them in the draft vocabulary,
out loud, to the user. Do not write code; speak sentences that use the
proposed types and verbs. If a sentence sounds natural, that primitive
is probably right. If it sounds like a translation exercise, something is
off.

## Conceptual review

Check these invariants:

- **Every primitive has one responsibility.** If you catch yourself saying
  "this type also handles …", split it.
- **Names are terms from the domain, not the library.** `Shift`, not
  `IntVar`; `Demand`, not `Constraint`.
- **Every relationship is either composition or reference**, not both, and
  the choice matches how the domain thinks about it (an order item *is
  part of* an order → composition; a trip *refers to* an employee →
  reference).
- **Every optional attribute has a clear meaning of "not set"** — no
  ambiguous nulls. The `dsl-implement` skill covers the "nothing" pitfalls.

## Feedback loop

Bugs and confusion at this stage are cheap. Each iteration:

1. Write one realistic program in the draft DSL.
2. Find the worst friction point.
3. Fix it (rename, split, merge, add a shortcut, remove a primitive).
4. Re-read the program aloud.
5. Repeat until reading is boring.

Stop iterating when two unrelated users describe the same scenario with
the same primitives unprompted. That is the signal the vocabulary has
settled.

## Exit criteria for the analyse phase

- glossary is stable (no renames in the last two iterations)
- at least three realistic programs have been written in the draft
  vocabulary without forcing
- open questions from collecting have been resolved, deferred, or turned
  into explicit parameters
- version-one scope fits on one page

Hand off to `dsl-design`.
