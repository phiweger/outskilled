# Collecting

Gather the raw material the DSL has to speak about. Goal: end with a
glossary and a pile of real examples you could re-express in a candidate
vocabulary.

## Sources, in order of usefulness

1. **Real examples the domain has already produced.** Historical shift
   rosters, real tax returns, actual pipeline configs. These are the ground
   truth; the DSL has to express them.
2. **Hidden languages.** Spreadsheets, ticket templates, email macros, shared
   Notion pages. People build these when no formal language exists; the
   columns and fields are already half-designed abstractions.
3. **Written material.** Official documentation, regulations, library
   manuals. Useful but usually over-specified or out of date.
4. **The subject-matter expert**, in a working session. Listen actively. Do
   not propose abstractions in the first meeting; collect vocabulary.

## Signals you are in the right domain

- The experts already have a word for it. If you find yourself inventing a
  name for a concept, that concept probably does not belong in the DSL
  yet — or you are talking to the wrong expert.
- Two examples from the wild use the same word the same way.
- A rule keeps recurring across otherwise unrelated examples — that is a
  candidate for a first-class abstraction.

## Signals you are on thin ice

- The expert uses a different word for the same thing every time.
  → Terminology is unstable; defer abstraction.
- The library's concepts do not map cleanly onto the domain's concepts.
  → The DSL is doing real work here; budget for it.
- The domain has no real examples yet, only aspirations.
  → Probably too early for a DSL. Build a prototype in the raw library first.

## Dealing with uncertainty

Uncertainty is not a bug at this stage. Mark anything you cannot resolve with
a confidence level (*sure / think-so / guess*) and keep going. Come back to
the *guess* items in the **Thinking** step and either resolve them, defer
them, or make them explicit variation points (parameters).

## Capture

Keep everything in one document as you go:

```
Glossary
  Shift       — a contiguous block of time a person is rostered for
  Assignment  — one person taking one shift
  Demand      — number of people required to cover a given time

Viewpoints (candidates)
  Who         — people, skills, availability
  When        — calendar, demand, shifts
  Rules       — legal limits, preferences, fairness

Open questions (confidence)
  Are breaks modelled? (guess — no real examples yet)
  Can a shift span midnight? (think-so — only one example)
```

This is the hand-off to **Thinking**. Do not try to design the DSL yet.
