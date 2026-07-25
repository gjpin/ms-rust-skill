"""Generate the Microsoft Pragmatic Rust Guidelines Agent Skill."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import httpx
from jinja2 import Environment, FileSystemLoader

GUIDELINES_URL = "https://microsoft.github.io/rust-guidelines/agents/all.txt"
REPO_ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = REPO_ROOT / "templates"
SECTION_SEPARATOR_RE = re.compile(r"^---\s*$")
H1_RE = re.compile(r"^#\s+(.+?)\s*$")


@dataclass(frozen=True)
class SectionSpec:
    """Describe one expected upstream guideline section."""

    title: str
    filename: str
    trigger: str


SECTION_REGISTRY = (
    SectionSpec(
        "AI Guidelines",
        "01_ai_guidelines.md",
        "AI-assisted development, APIs intended to be easy for agents to use, or agent-facing examples and documentation.",
    ),
    SectionSpec(
        "Application Guidelines",
        "02_application_guidelines.md",
        "Applications, CLIs, desktop software, application error handling, or application-specific runtime choices.",
    ),
    SectionSpec(
        "Correctness Guidelines",
        "03_correctness_guidelines.md",
        "Correctness-sensitive behavior, parsing, invariants, error handling, concurrency, edge cases, unsafe code, or soundness.",
    ),
    SectionSpec(
        "Documentation",
        "04_documentation.md",
        "Rust-facing API docs, doc comments, crate or module documentation, examples, or documentation structure.",
    ),
    SectionSpec(
        "FFI Guidelines",
        "05_ffi_guidelines.md",
        "FFI boundaries, dynamic libraries, ABI concerns, or data shared across Rust compilation artifacts.",
    ),
    SectionSpec(
        "Library Guidelines",
        "06_library_guidelines.md",
        "Library crates, public APIs, crate boundaries, or dependency choices.",
    ),
    SectionSpec(
        "Macros Guidelines",
        "07_macros_guidelines.md",
        "Declarative or procedural macros, macro APIs, macro hygiene, or macro diagnostics.",
    ),
    SectionSpec(
        "Performance Guidelines",
        "08_performance_guidelines.md",
        "Measured performance work, allocation or memory behavior, throughput, latency, or async scheduling.",
    ),
    SectionSpec(
        "Project Guidelines",
        "09_project_guidelines.md",
        "Cargo manifests, workspace layout, package boundaries, repository structure, or project configuration.",
    ),
    SectionSpec(
        "Safety",
        "10_safety.md",
        "An upstream title-only placeholder; unsafe and soundness guidance is in Correctness Guidelines.",
    ),
    SectionSpec(
        "Universal Guidelines",
        "11_universal_guidelines.md",
        "Every in-scope Rust task; this is the baseline guide.",
    ),
    SectionSpec(
        "Libraries / Building Guidelines",
        "12_libraries_building_guidelines.md",
        "Reusable libraries, Cargo features, platform support, or native -sys crates.",
    ),
    SectionSpec(
        "Libraries / Interoperability Guidelines",
        "13_libraries_interoperability_guidelines.md",
        "Public library types, dependencies exposed in APIs, Send/Sync, or native-handle escape hatches.",
    ),
    SectionSpec(
        "Libraries / Resilience Guidelines",
        "14_libraries_resilience_guidelines.md",
        "Testability, I/O abstraction, global state, feature-gated test utilities, or library resilience.",
    ),
    SectionSpec(
        "Libraries / UX Guidelines",
        "15_libraries_ux_guidelines.md",
        "Ergonomic library APIs, error types, runtime abstractions, traits, or crate organization.",
    ),
)

LEGACY_ROOT_FILENAMES = (
    "01_ai_guidelines.md",
    "02_application_guidelines.md",
    "03_documentation.md",
    "04_ffi_guidelines.md",
    "05_library_guidelines.md",
    "06_performance_guidelines.md",
    "07_safety_guidelines.md",
    "08_universal_guidelines.md",
    "09_libraries_building_guidelines.md",
    "10_libraries_interoperability_guidelines.md",
    "11_libraries_resilience_guidelines.md",
    "12_libraries_ux_guidelines.md",
)


class SourceValidationError(ValueError):
    """Raised when the combined upstream source differs from the registry."""


def content_hash(content: str) -> str:
    """Return the SHA-256 hex digest of content."""
    return hashlib.sha256(content.encode()).hexdigest()


def download_guidelines() -> str:
    """Fetch the combined guidelines from Microsoft."""
    response = httpx.get(GUIDELINES_URL, timeout=30, follow_redirects=True)
    response.raise_for_status()
    return response.text


def parse_sections(content: str) -> list[tuple[str, str]]:
    """Parse and validate the delimited top-level guideline sections."""
    lines = content.splitlines()
    separators = [index for index, line in enumerate(lines) if SECTION_SEPARATOR_RE.fullmatch(line)]
    if len(separators) < 2:
        raise SourceValidationError("expected delimited guideline sections")

    sections: list[tuple[str, str]] = []
    for start, end in zip(separators, separators[1:]):
        raw_section = lines[start + 1:end]
        while raw_section and not raw_section[0].strip():
            raw_section.pop(0)
        while raw_section and not raw_section[-1].strip():
            raw_section.pop()
        if not raw_section:
            raise SourceValidationError("found an empty guideline section")

        heading = H1_RE.fullmatch(raw_section[0])
        if heading is None:
            raise SourceValidationError("each guideline section must begin with an H1 heading")
        sections.append((heading.group(1), "\n".join(raw_section) + "\n"))
    return sections


def validate_sections(sections: list[tuple[str, str]]) -> None:
    """Require the source sections to exactly match the ordered registry."""
    titles = [title for title, _ in sections]
    expected = [section.title for section in SECTION_REGISTRY]
    duplicates = sorted({title for title in titles if titles.count(title) > 1})
    if duplicates:
        raise SourceValidationError(f"duplicate source section(s): {', '.join(duplicates)}")
    unknown = [title for title in titles if title not in expected]
    if unknown:
        raise SourceValidationError(f"unknown source section(s): {', '.join(unknown)}")
    missing = [title for title in expected if title not in titles]
    if missing:
        raise SourceValidationError(f"missing source section(s): {', '.join(missing)}")
    if titles != expected:
        raise SourceValidationError("source section order does not match the section registry")


def render_skill_md(
    sections: tuple[SectionSpec, ...], template_dir: Path = TEMPLATE_DIR
) -> str:
    """Render the skill instructions from the template and section registry."""
    environment = Environment(
        loader=FileSystemLoader(template_dir),
        keep_trailing_newline=True,
    )
    return environment.get_template("SKILL.md.j2").render(sections=sections)


def build_artifacts(content: str, template_dir: Path = TEMPLATE_DIR) -> dict[Path, str]:
    """Build every generated artifact in memory after source validation."""
    parsed_sections = parse_sections(content)
    validate_sections(parsed_sections)
    contents_by_title = dict(parsed_sections)
    included_sections = tuple(
        section
        for section in SECTION_REGISTRY
        if contents_by_title[section.title].partition("\n")[2].strip()
    )
    artifacts = {
        Path("SKILL.md"): render_skill_md(included_sections, template_dir),
        Path("all.txt.sha256"): f"{content_hash(content)}\n",
    }
    for section in included_sections:
        artifacts[Path("references") / section.filename] = contents_by_title[section.title]
    return artifacts


def atomic_write(path: Path, content: str) -> None:
    """Atomically replace path with UTF-8 content."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as temporary_file:
            temporary_file.write(content)
        os.replace(temporary_name, path)
    except BaseException:
        Path(temporary_name).unlink(missing_ok=True)
        raise


def write_artifacts(root: Path, artifacts: dict[Path, str]) -> None:
    """Write generated artifacts and remove only known legacy root files."""
    for relative_path, content in artifacts.items():
        atomic_write(root / relative_path, content)
        print(f"Wrote: {relative_path}")
    for filename in LEGACY_ROOT_FILENAMES:
        path = root / filename
        if path.is_file():
            path.unlink()
            print(f"Removed legacy file: {filename}")
    generated_references = {
        path.name for path in artifacts if path.parent == Path("references")
    }
    for filename in (section.filename for section in SECTION_REGISTRY):
        if filename in generated_references:
            continue
        path = root / "references" / filename
        if path.is_file():
            path.unlink()
            print(f"Removed empty reference: references/{filename}")


def check_artifacts(root: Path, artifacts: dict[Path, str]) -> list[Path]:
    """Return generated artifacts that do not match the working tree."""
    drifted = [
        relative_path
        for relative_path, content in artifacts.items()
        if not (root / relative_path).is_file()
        or (root / relative_path).read_text(encoding="utf-8") != content
    ]
    drifted.extend(
        Path(filename) for filename in LEGACY_ROOT_FILENAMES if (root / filename).is_file()
    )
    generated_references = {
        path.name for path in artifacts if path.parent == Path("references")
    }
    drifted.extend(
        Path("references") / section.filename
        for section in SECTION_REGISTRY
        if section.filename not in generated_references
        and (root / "references" / section.filename).is_file()
    )
    return drifted


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        help="read combined guidelines from a local file instead of downloading them",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="check generated artifacts for drift without writing files",
    )
    return parser.parse_args()


def main() -> int:
    """Generate the skill or check it for drift."""
    args = parse_args()
    try:
        if args.source:
            content = args.source.read_text(encoding="utf-8")
            print(f"Reading guidelines from {args.source}...")
        else:
            print(f"Downloading guidelines from {GUIDELINES_URL}...")
            content = download_guidelines()
        artifacts = build_artifacts(content)
    except (OSError, httpx.HTTPError, SourceValidationError) as error:
        print(f"Generation failed: {error}", file=sys.stderr)
        return 1

    if args.check:
        drifted = check_artifacts(REPO_ROOT, artifacts)
        if drifted:
            print("Generated artifacts have drifted:", file=sys.stderr)
            for path in drifted:
                print(f"  {path}", file=sys.stderr)
            return 1
        print("Generated artifacts match the selected source.")
        return 0

    write_artifacts(REPO_ROOT, artifacts)
    print(f"Done. Generated {len(artifacts) - 2} reference file(s) plus SKILL.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
