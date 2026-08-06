# End-to-end workflow

Copy this checklist into your working plan. Tick items as you go. Each phase
has its own skill with the details; this page is just the spine.

```
- [ ] 1. Analyse     (skill: dsl-analyze)
    - [ ] Scope the domain: what is IN, what is OUT
    - [ ] Collect vocabulary from the library, docs, and real examples
    - [ ] Identify viewpoints — orthogonal concerns that should stay separate
    - [ ] Find the "hidden languages" users already improvise (spreadsheets, tickets)
    - [ ] Pick a version-one subset you can implement end-to-end
- [ ] 2. Design      (skill: dsl-design)
    - [ ] Decide the behavioral paradigm(s) — declarative default, imperative escape hatch
    - [ ] List the structural primitives (types, instances, parametrisation)
    - [ ] Pick the abstraction patterns the domain needs (dsl-design → patterns)
    - [ ] Make conscious choices on each design dimension (dsl-design → dimensions)
- [ ] 3. Implement   (skill: dsl-implement)
    - [ ] Pydantic model per structural primitive; no inheritance before you need it
    - [ ] Composition operators that return new values (no mutation)
    - [ ] Constraints as Pydantic validators; semantic checks via external solver
    - [ ] A single entry point that binds the model to the underlying library
- [ ] 4. Validate    (skill: dsl-validate)
    - [ ] Agent writes a realistic program in the DSL — does it work first try?
    - [ ] Where the agent stumbles, fix the DSL, not the agent's prompt
    - [ ] Name things the way the subject-matter expert says them aloud
    - [ ] Ship version one; schedule the next iteration
```

## Stop-conditions for each phase

- **Analyse** stops when you can write a three-paragraph description of the
  domain using only its own vocabulary and another person says "yes, that's
  what we do".
- **Design** stops when you can describe a representative program as types +
  values on paper, without code, and it reads naturally.
- **Implement** stops when a real example program round-trips: Pydantic in →
  library call → answer out.
- **Validate** stops when an agent you haven't coached can write a new program
  in the DSL without asking for the library's documentation.

## Anti-patterns that cut across all phases

- Jumping to code before the vocabulary is stable.
- Exposing the library's surface directly and calling it a DSL.
- Adding a primitive for something that happens once.
- Making users (agents) define their own types (the `dsl-implement` skill covers why).
- Premature inheritance or parametrisation. Prefer copy-paste until the third
  use case forces the abstraction.
