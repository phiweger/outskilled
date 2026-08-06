# distilled_skills

A skill collection derived from source material the repository may
**reference but not contain**. Six skills for building Python DSLs
that LLM agents can drive, read out of ~1,300 pages of published
literature on DSL engineering and domain analysis.

Where `agent_demo` shows the *mechanism* — discovery, manifest,
`load_skill` round trip — this example shows where skill content
comes from, and how to keep the provenance honest when the sources
are third-party books you cannot redistribute.

```
distilled_skills/
├── SOURCES.md        what was read, what was not copied, chapter → file mapping
├── sources.yaml      the same, machine-readable
├── DERIVATION.md     the prompts and method, verbatim, repeatable on other material
├── BLOG.md           what distillation does and does not buy you
└── skills/
    ├── skills.yaml
    ├── dsl/                 orienting entry point → routes to a phase
    ├── dsl-analyze/         domain analysis
    ├── dsl-design/          abstraction design
    ├── dsl-implement/       Python realisation
    ├── dsl-validate/        iteration
    └── dsl-shift-planning/  worked example (or-tools CP-SAT)
```

## What it demonstrates

**Level 3 in practice.** Every skill keeps its supporting material
under `references/` (SPEC §1.2). The discovery walker does not
descend into those directories — the skill is one unit — but
`read_skill_resource` reads them on demand, so `dsl-implement` ships
a 67-line body and ~740 lines of reference that only load when the
body's instructions call for them.

```python
from outskilled import SkillRegistry

reg = SkillRegistry.from_config("examples/distilled_skills/skills/skills.yaml")
reg.load("dsl-design")                                        # Level 2: the body
reg.resolve_resource("dsl-design", "references/patterns.md")  # Level 3: on demand
```

**A skill tree with routing.** `dsl` is an entry point whose job is
to hand off; the four phase skills are meant to be picked up as a
conversation moves between phases. Worth reading the six
`<description>` fields in the manifest together — they are written to
be mutually exclusive, which is what makes routing work. (Under
`outskilled` the model reaches them by calling `load_skill`; the
bodies also say "skill: dsl-design" in prose, which is what hosts
that auto-activate on descriptions key off.)

**Provenance that survives review.** `SOURCES.md` maps source chapter
to skill file and states plainly what was not copied. The book PDFs
are not in this repo and nothing here needs them at runtime.

## Try it

```bash
pip install -e ".[pydantic-ai]"

python -c "from outskilled import SkillRegistry; \
  print(SkillRegistry.from_config('examples/distilled_skills/skills/skills.yaml').manifest_xml())"
```

Or wire the bundle into an agent, same as `agent_demo`:

```python
from outskilled.pydanticai import skill_aware_agent

agent = skill_aware_agent(
    "anthropic:claude-sonnet-4-6",
    skills="examples/distilled_skills/skills/skills.yaml",
    resource_tool=True,   # Level 3 — this bundle has 13 reference files
)
```

`tests/test_example_bundles.py` covers the bundle: it loads, it
validates, and every relative link in every skill file resolves.

## Using the skills outside this repo

The bundle is self-contained and conforms to the [Agent Skills
standard](https://agentskills.io) — copy `skills/` into
`~/.claude/skills/` (or any host's skill directory) and it works
there too. `skills.yaml` is `outskilled`'s config and is ignored by
hosts that do not read it.
