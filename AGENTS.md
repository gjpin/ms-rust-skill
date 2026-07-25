# Repository Guide

## Purpose

This repository packages Microsoft's Pragmatic Rust Guidelines as a portable
Agent Skill. The implementation is a Python 3.12+ generator that validates the
upstream combined source, writes routed references, and renders `SKILL.md`.

## Repository layout

- `generate.py` is the generator entry point. Its explicit, ordered registry
  validates the 15 expected upstream headings.
- `templates/SKILL.md.j2` is the source template for `SKILL.md`.
- `references/` contains generated, non-empty guideline documents. The current
  snapshot has 13: the title-only `Library Guidelines` and `Safety` headings are
  intentionally omitted.
- `SKILL.md` is generated from the template and the non-empty document list.
- `all.txt.sha256` records the SHA-256 of the selected upstream content.
- `tests/fixtures/current-all.txt` is the committed current upstream fixture.
- `tests/` contains offline unit tests for parsing, validation, generation,
  drift detection, and evaluation JSON.
- `evals/` contains trigger and task evaluation corpora and run instructions.
- `.github/workflows/validate.yml` runs compilation, tests, offline drift
  checking, skill schema validation, and whitespace checks.

## Working conventions

- Make focused changes; preserve generated files unless intentionally updating
  the upstream guideline snapshot.
- Edit `templates/SKILL.md.j2`, not `SKILL.md`, for persistent skill wording or
  routing changes.
- Do not hand-edit `references/*.md`, `SKILL.md`, or `all.txt.sha256`; regenerate
  them together.
- The default generation run downloads the Microsoft source. Use
  `--source PATH` for a reproducible offline run and `--check` to detect drift
  without writing files.
- The generator validates unknown, missing, duplicate, out-of-order, and
  structurally invalid headings before writing. It omits every title-only
  section and removes stale generated files for such sections.
- A generation run may update the complete generated set, including removing
  explicitly known legacy root-level files and omitted empty references. Inspect
  its diff carefully.
- Keep generated output committed. Maintain the generator's standard-library-
  first style, type annotations, and concise American-English docstrings and
  comments.

## Commands

Use `uv` for dependency management and execution:

```bash
# Install or synchronize the project environment
uv sync

# Refresh from the current Microsoft source
uv run generate.py

# Regenerate from the committed upstream fixture, without network access
uv run generate.py --source tests/fixtures/current-all.txt

# Verify generated artifacts match the fixture without writing files
uv run generate.py --source tests/fixtures/current-all.txt --check

# Run offline tests and syntax validation
uv run python -m unittest discover -s tests -v
uv run python -m compileall -q generate.py
```

## Change-specific guidance

- **Generator behavior:** Update `generate.py`, add or update offline tests, and
  use the fixture for deterministic validation. Update the registry and fixture
  together only when refreshing the upstream snapshot.
- **Skill wording or routing:** Update `templates/SKILL.md.j2`, regenerate from
  the fixture, and inspect `SKILL.md` links. Do not link an omitted empty
  reference.
- **Guideline refresh:** Run `uv run generate.py`, then commit the fixture,
  `references/`, `SKILL.md`, and `all.txt.sha256` as one coherent update. Confirm
  the registry still matches the source headings and empty sections remain
  omitted.
- **Evaluation changes:** Keep `evals/*.json` valid and update expectations when
  routing changes. The evaluation files are release evidence, not runtime skill
  context.
- **Dependencies:** Update `pyproject.toml` and refresh `uv.lock` when needed.

## Validation checklist

Before handing off a change:

1. Run the relevant generator command and offline checks above.
2. Run `git diff --check`.
3. Confirm only intended generated references were added, updated, or removed.
4. For generated-output changes, inspect rendered `SKILL.md` for correct links
   and ensure no title-only source section has a reference file or routing link.
