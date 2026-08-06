"""Checks that every skill bundle under `examples/` stays conforming.

The bundles are documentation as much as code — they are the first
thing a reader copies. These tests keep them from rotting: each one
must load, validate, and have every relative link in every skill file
resolve to a real file inside that skill's directory.

That last check is what catches the failure mode where a reference
file moves (say, into `references/`) and a link in a body is left
pointing at the old path. The registry raises on nothing here — a
dangling markdown link is invisible to discovery — so it needs a
test.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from outskilled import SkillRegistry

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = REPO_ROOT / "examples"

# `[text](target)` — we only care about the target.
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "#")


def _bundle_configs() -> list[Path]:
    return sorted(EXAMPLES.glob("*/skills/skills.yaml"))


def _bundle_id(config: Path) -> str:
    return config.relative_to(EXAMPLES).parts[0]


BUNDLES = _bundle_configs()


def test_examples_directory_has_bundles() -> None:
    """Guard against the glob silently matching nothing."""
    assert BUNDLES, f"no skills.yaml found under {EXAMPLES}"


@pytest.mark.parametrize("config", BUNDLES, ids=_bundle_id)
def test_bundle_loads_and_validates(config: Path) -> None:
    """Construction validates every SKILL.md, so this is the spec check."""
    registry = SkillRegistry.from_config(config)
    assert len(registry) > 0, f"{config} discovered no skills"


@pytest.mark.parametrize("config", BUNDLES, ids=_bundle_id)
def test_relative_links_resolve(config: Path) -> None:
    """Every relative markdown link points at a real file in the skill.

    Links are resolved relative to the *linking file's* directory,
    then handed to `resolve_resource`, which also enforces that the
    target stays inside the skill directory.
    """
    registry = SkillRegistry.from_config(config)
    broken: list[str] = []

    for skill in registry.skills():
        for md_file in sorted(skill.skill_dir.rglob("*.md")):
            rel = md_file.relative_to(skill.skill_dir)
            text = md_file.read_text(encoding="utf-8")
            for target in MARKDOWN_LINK.findall(text):
                if target.startswith(EXTERNAL_PREFIXES):
                    continue
                candidate = (rel.parent / target).as_posix()
                try:
                    registry.resolve_resource(skill.name, candidate)
                except Exception as exc:
                    # Deliberately broad: collect every failure so the
                    # assertion reports all dangling links at once
                    # rather than dying on the first one.
                    broken.append(
                        f"{skill.name}/{rel} -> {target} ({type(exc).__name__})"
                    )

    assert not broken, "dangling links:\n  " + "\n  ".join(broken)


def test_distilled_skills_bundle_contents() -> None:
    """The distilled_skills bundle is referenced by name in the docs."""
    config = EXAMPLES / "distilled_skills" / "skills" / "skills.yaml"
    registry = SkillRegistry.from_config(config)

    assert registry.names() == [
        "dsl",
        "dsl-analyze",
        "dsl-design",
        "dsl-implement",
        "dsl-shift-planning",
        "dsl-validate",
    ]
    # Supporting material lives under `references/` (SPEC §1.2), which
    # discovery must not descend into — 6 skills, not 6 + 13.
    assert len(registry) == 6


def test_no_source_material_committed() -> None:
    """The books this bundle is derived from must never be vendored.

    `SOURCES.md` promises the PDFs are not in the repo. This asserts
    it, so the promise cannot quietly stop being true.
    """
    forbidden = {".pdf", ".epub", ".mobi", ".djvu", ".azw3"}
    found = [
        p.relative_to(REPO_ROOT).as_posix()
        for p in EXAMPLES.rglob("*")
        if p.is_file() and p.suffix.lower() in forbidden
    ]
    assert not found, f"source material must not be committed: {found}"
