# From reading list to skill collection

This directory holds six skills for building Python DSLs that LLM
agents can drive. They were produced by working through the standard
literature on DSL engineering and domain analysis — two books and
their companion slide decks, about 1,300 pages in all — and writing
down an operational understanding of it in a form an agent can load
on demand.

The books are not in this repository and will not be. They are not
ours to redistribute — they are published from their author's own
sites. What a public repo can do is name them exactly, record which
chapter shaped which file, and send you upstream. That constraint is
the reason this example exists.

## The constraint is the useful part

Not being able to paste the source in is a feature. It rules out the
failure mode where you ship a compressed copy of someone's book and
call it a skill. You have to have understood the material well enough
to write it in your own terms, for your own substrate — here Python
and Pydantic, while the sources work in language workbenches.

It also forces provenance to be explicit. `SOURCES.md` maps chapter
to file; the skill bodies cite inline. If you cannot say which
chapter a claim came from, you probably wrote it from prior knowledge
and should mark it as yours rather than borrow authority for it.

## What this gets you

The first 80% — and it is worth being precise about which 80%.

A skill like this carries documented, named patterns and applies them
consistently. Without it, a model asked to design a domain
abstraction reaches for whatever its training distribution suggests:
inheritance where composition belongs, over-specified types where a
parameter would do, going meta at the first sign of repetition. The
output compiles, and the design is wrong in ways that only surface
months later.

With it, the model follows a methodology a field spent decades
developing. That is a real improvement, and it is cheap to obtain.

## What it does not get you

The skill is one reading of published material. It is not the
practice that produced the material.

It has no judgement about when the methodology does not apply. It
carries nothing unpublished — the failed projects, the client work,
the cases that shaped the patterns but never made the book. It cannot
generate a new pattern, only apply catalogued ones. Faced with a
problem outside the catalogue it will confidently apply the nearest
match, which is worse than not knowing.

None of that is a residual to be mopped up later. It is the part that
needed a person all along.

## Better questions, not fewer experts

The framing worth pushing back on is *distil the expert, skip the
expert*.

What reading the literature and writing it down actually buys is a
better starting position. Before, you would ask an author questions
answered on page 40. After, you can ask the ones that are not in the
book: why this dimension and not that one, what breaks at scale, what
you would change knowing what you know now. Those are questions worth
someone's time, and you cannot ask them without doing the reading
first.

The distillation is the entry ticket to a conversation, not a
substitute for it. It raises the floor. The ceiling is unchanged, and
still belongs to the people who did the work.

Which is why the sources stay first-class here. Buy the books. Read
them. This directory is an index into them — and a lossy one. It
exists to get an agent moving, not to save you the reading.

## Why DSLs

The payload happens to be DSLs because that is where the constraint
argument is sharpest. Point a model at a library with three hundred
classes and it hallucinates: methods that do not exist, swapped
parameters, compositions that violate preconditions no docstring
mentions. A thin typed layer — Pydantic records and a handful of
functions that speak the subject matter — removes the guessing.
Everything the agent writes is a value; violations are typed errors;
one function knows the underlying library exists.

Every property the literature likes about DSLs (narrow semantics,
static checkability, making the illegal unrepresentable) turns out to
also reduce an agent's failure surface. Skills tell an agent how to
think about a domain; a DSL constrains how it acts on one. Neither
alone is enough.

## A note on trust

Skills are trusted instructions. A manifest builder reads them at
startup and injects their bodies into context as authoritative text.
For first-party skills reviewed in pull requests, fine. The moment
anyone installs third-party skills, the loader becomes a security
boundary — and most loaders, including this one, are not written as
security boundaries. They parse frontmatter and read files. They do
not scan for hidden Unicode or verify provenance. Know which mode you
are in.

---

**Sources.** Voelter, M. *DSL Engineering* (2013),
[dslbook.org](http://dslbook.org). Voelter, M. *How to Understand
Almost Anything*, v2 (2024),
[voelter.de/HTUAA](http://voelter.de/HTUAA). Full citation and the
chapter-to-file mapping in [SOURCES.md](SOURCES.md); the prompts that
produced the skills in [DERIVATION.md](DERIVATION.md).

**Further reading.** [Claude Code skills
docs](https://code.claude.com/docs/en/skills) · [Skill best
practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
· [Agent Skills open standard](https://agentskills.io) ·
[AI Coding Agents & Domain-Specific
Languages](https://devblogs.microsoft.com/all-things-azure/ai-coding-agents-domain-specific-languages/)
(Microsoft, 2025).
