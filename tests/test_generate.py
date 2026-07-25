"""Offline tests for the deterministic skill generator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import generate


REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "current-all.txt"


class GeneratorTests(unittest.TestCase):
    """Verify source validation and artifact drift detection."""

    def setUp(self) -> None:
        self.source = FIXTURE.read_text(encoding="utf-8")

    def test_current_fixture_matches_the_complete_registry(self) -> None:
        sections = generate.parse_sections(self.source)
        self.assertEqual(
            [title for title, _ in sections],
            [section.title for section in generate.SECTION_REGISTRY],
        )
        artifacts = generate.build_artifacts(self.source)
        self.assertEqual(len(artifacts), 15)
        self.assertEqual(
            set(artifacts) - {Path("SKILL.md"), Path("all.txt.sha256")},
            {
                Path("references") / section.filename
                for section in generate.SECTION_REGISTRY
                if section.title not in {"Library Guidelines", "Safety"}
            },
        )
        self.assertNotIn(Path("references/06_library_guidelines.md"), artifacts)
        self.assertNotIn(Path("references/10_safety.md"), artifacts)
        self.assertIn("unsafe code, or soundness", artifacts[Path("SKILL.md")])
        self.assertNotIn("[Safety](references/10_safety.md)", artifacts[Path("SKILL.md")])
        self.assertNotIn(
            "[Library Guidelines](references/06_library_guidelines.md)",
            artifacts[Path("SKILL.md")],
        )

    def test_invalid_sources_fail_before_any_write(self) -> None:
        without_macros = "".join(
            f"---\n\n{section}\n"
            for title, section in generate.parse_sections(self.source)
            if title != "Macros Guidelines"
        ) + "---\n"
        variants = (
            self.source.replace("# Correctness Guidelines", "# Unexpected Guidelines", 1),
            self.source.replace("# Correctness Guidelines", "# AI Guidelines", 1),
            without_macros,
            self.source.replace("# AI Guidelines", "Not a heading", 1),
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "unchanged.txt"
            marker.write_text("keep", encoding="utf-8")
            for variant in variants:
                with self.assertRaises(generate.SourceValidationError):
                    generate.build_artifacts(variant)
                self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
                self.assertEqual(list(root.iterdir()), [marker])

    def test_generation_is_deterministic_and_check_reports_drift(self) -> None:
        artifacts = generate.build_artifacts(self.source)
        self.assertEqual(artifacts, generate.build_artifacts(self.source))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            generate.write_artifacts(root, artifacts)
            self.assertEqual(generate.check_artifacts(root, artifacts), [])
            target = root / "references" / generate.SECTION_REGISTRY[0].filename
            target.write_text("modified\n", encoding="utf-8")
            self.assertEqual(generate.check_artifacts(root, artifacts), [target.relative_to(root)])


class EvalFixtureTests(unittest.TestCase):
    """Keep evaluation corpora valid JSON with their expected shape."""

    def test_eval_fixtures_are_well_formed(self) -> None:
        trigger = json.loads((REPO_ROOT / "evals" / "trigger-corpus.json").read_text())
        tasks = json.loads((REPO_ROOT / "evals" / "task-cases.json").read_text())
        self.assertEqual(len(trigger["cases"]), 20)
        self.assertEqual(sum(case["should_trigger"] for case in trigger["cases"]), 10)
        self.assertEqual(len(tasks["cases"]), 6)
        for case in tasks["cases"]:
            self.assertTrue(case["expected_guides"])
            self.assertTrue(case["validation"])


if __name__ == "__main__":
    unittest.main()
