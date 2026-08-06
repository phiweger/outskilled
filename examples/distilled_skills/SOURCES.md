# Sources

The skills in `skills/` are a reading of the material below. They are
not a substitute for it. If the subject matters to your work, go to
the sources — they are better than our summary of them, and they are
where the ideas came from.

## Derived from

### Books

**Voelter, Markus.** *DSL Engineering — Designing, Implementing and
Using Domain-Specific Languages.* 2013. 558 pp.
<http://dslbook.org>

Design dimensions (ch 4), fundamental behavioural paradigms (ch 5),
and modularisation (ch 16). The accompanying design and
implementation slide decks (308 pp / 210 pp, same site) were used as
supplementary material.

**Voelter, Markus.** *How to Understand Almost Anything — A
Practitioner's Guide to Domain Analysis.* v2, 2024. 230 pp.
<http://voelter.de/HTUAA>

Chapters 2–4 (Collecting / Thinking / Validating) shape the
`dsl-analyze` skill. Chapter 6 (*Abstracting*) is the pattern
catalogue behind `dsl-design/references/patterns.md`.

Both are distributed by the author as free downloads from the sites
above. **Confirm the current terms at the source before relying on
them** — this file records where the material came from, not a
licence grant.

### Web

| Source | Used for |
|---|---|
| [AI Coding Agents & Domain-Specific Languages](https://devblogs.microsoft.com/all-things-azure/ai-coding-agents-domain-specific-languages/) (Microsoft, 2025) | The accuracy findings in `dsl/SKILL.md`; the seed-with-examples practice in `dsl-validate` |
| [Claude Code skills docs](https://code.claude.com/docs/en/skills) | SKILL.md frontmatter and loading model |
| [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | Progressive disclosure, description writing, naming |
| [mgechev/skills-best-practices](https://github.com/mgechev/skills-best-practices) | Community distillation of the same |
| [Agent Skills open standard](https://agentskills.io) | The format these skills conform to |
| [or-tools](https://github.com/google/or-tools) | The library the worked example wraps |

## Not in this repo

The book PDFs. They are the authors' work and are not ours to
redistribute, so this bundle references them and stops there. Nothing
under `skills/` requires them at runtime — the skills stand alone. If
you want to check our reading against the originals, download them
yourself from the URLs above.

## Not copied

No excerpts, no figures, no reproduced tables, no paraphrase-by-
sentence. The pattern catalogue in
`dsl-design/references/patterns.md` uses the literature's **pattern
names** — terms of art that exist so practitioners can refer to the
same thing — with descriptions written from scratch for a Python and
Pydantic substrate the books do not cover. Where the books use Xtext,
MPS, or Spoofax, we translated the idea rather than the text.

Individual skill files cite the chapter they lean on, inline, so a
reader can go upstream from any claim.

## Mapping

| Source | Chapter | Skill file |
|---|---|---|
| HTUAA | 2 — Collecting | `dsl-analyze/references/collecting.md` |
| HTUAA | 3 — Thinking | `dsl-analyze/references/thinking.md` |
| HTUAA | 4 — Validating | `dsl-analyze/references/validating.md` |
| HTUAA | 6 — Abstracting | `dsl-design/references/patterns.md` |
| HTUAA | 6 — Abstracting | `dsl-implement/references/pydantic-types.md` (context objects) |
| HTUAA | 6 — Abstracting | `dsl-implement/references/anti-patterns.md` (optionality) |
| DSL Engineering | 4 — Design dimensions | `dsl-design/references/dimensions.md` |
| DSL Engineering | 5 — Paradigms | `dsl-design/references/paradigms.md` |
| DSL Engineering | 16 — Modularisation | `dsl-design/references/patterns.md` |
| Microsoft (2025) | — | `dsl/SKILL.md`, `dsl-validate/SKILL.md` |

`dsl-implement/` borrows two specific points from the books — the
context-object pattern and the observation about optional types going
unused — and is otherwise our own Python practice.
`dsl-shift-planning/` and `dsl-validate/` are not derived from the
books at all; they are our own or-tools and iteration practice,
written to give the analysis and design phases somewhere to land.
