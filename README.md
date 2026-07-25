# ms-rust

> This project is a fork of [lx-industries/ms-rust-skill](https://gitlab.com/lx-industries/ms-rust-skill).

Microsoft's [Pragmatic Rust Guidelines](https://microsoft.github.io/rust-guidelines/guidelines/index.html) packaged as an open [Agent Skill](https://agentskills.io/).

The skill helps agents apply the relevant Microsoft guidance to Rust implementation and review work, Rust-facing API documentation, and relevant Cargo or workspace changes. It uses progressive disclosure: agents read the Universal guide and only the topical references that match the task.

## Install

The committed generated files make this directory ready to use after cloning. Install or link the directory wherever your Agent Skills-compatible client discovers skills; clients commonly use a `skills/` directory and require the directory name to match the `name` in `SKILL.md` (`ms-rust`). For example:

```bash
git clone git@github.com:gjpin/ms-rust-skill.git
ln -s "$(pwd)/ms-rust-skill" /path/to/your/skills/ms-rust
```

See your client’s documentation for its discovery location and whether it supports symlinks.

## Layout

- `SKILL.md` is the portable skill entry point and routes tasks to the references.
- `references/` contains the generated Microsoft guideline sections.
- `generate.py` downloads the upstream combined source, validates its exact section structure, and regenerates the references, `SKILL.md`, and `all.txt.sha256`.
- `all.txt.sha256` records the SHA-256 of the upstream snapshot for provenance and drift detection.

Consumers should follow the links in `SKILL.md`; numbered files are intentionally stored under `references/`.
Microsoft's current snapshot has 15 section headings, two of which are title-only placeholders and are intentionally omitted from `references/`. Unsafe and soundness guidance is routed to `Correctness Guidelines`, where Microsoft currently publishes it.

## Refresh the snapshot

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```bash
uv sync
uv run generate.py
```

The generator normally downloads Microsoft’s current source. Use a local fixture or saved snapshot for an offline, reproducible generation run:

```bash
uv run generate.py --source path/to/all.txt
uv run generate.py --source path/to/all.txt --check
```

`--check` writes nothing and exits non-zero if the generated artifacts do not match the selected source. The generator rejects unknown, missing, duplicate, out-of-order, or structurally invalid sections before writing anything.

The skill does not add source-code compliance stamps or other attestation comments. Its task report records the guidance consulted and any justified exceptions instead.

## Development checks

```bash
uv run python -m unittest discover -s tests -v
uv run python -m compileall -q generate.py
uv run generate.py --check
git diff --check
```

`evals/` contains the trigger and task evaluation corpora plus instructions for running isolated three-run comparisons before changing the skill description.

## Credits

Based on the original PowerShell implementation by [40tude](https://www.40tude.fr/docs/06_programmation/rust/019_ms_rust/ms_rust.html).

## License

The Pragmatic Rust Guidelines are copyrighted by Microsoft Corporation and licensed under the [MIT license](https://github.com/microsoft/rust-guidelines/blob/main/LICENSE).
