"""Offline positive/negative fixtures for the static validator."""
from pathlib import Path
import tempfile
import unittest

from lint_skill import REQUIRED_FILES, ROOT, lint, lint_frontmatter


class FrontmatterTests(unittest.TestCase):
    def check(self, body):
        return lint_frontmatter(f"---\n{body}\n---\n# Skill\n", "agentic-sdlc")

    def test_valid_forms(self):
        for body in (
            "name: agentic-sdlc\ndescription: A valid description",
            "description: >-\n  Multi-line description\n  with continuation.\nname: agentic-sdlc",
            "name: agentic-sdlc\nlicense: MIT\nmetadata:\n  version: '1'\ndescription: |\n  A valid description.\n  Another line.",
            "description: 'Quoted: description'\nname: agentic-sdlc",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.check(body), [])

    def test_invalid_forms(self):
        for body in (
            "name: agentic-sdlc",
            "name: agentic-sdlc\ndescription: ''",
            "name: agentic-sdlc\ndescription: '   '",
            "name: agentic-sdlc\ndescription: " + "x" * 1025,
            "name: agentic-sdlc\ndescription: [not, a, string]",
            "name: wrong\ndescription: Valid",
            "name: agentic-sdlc\ndescription: [invalid",
        ):
            with self.subTest(body=body):
                self.assertTrue(self.check(body))

    def test_delimiters(self):
        self.assertTrue(lint_frontmatter("name: agentic-sdlc", "agentic-sdlc"))
        self.assertTrue(lint_frontmatter("---\nname: agentic-sdlc", "agentic-sdlc"))


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "agentic-sdlc"
        self.root.mkdir()
        self.write("SKILL.md", "---\nname: agentic-sdlc\ndescription: Valid\n---\n")
        for relative in REQUIRED_FILES:
            self.write(relative, "# Valid heading\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_valid_fixture_and_real_tree(self):
        self.write("references/review.md", "[Valid](delivery.md#valid-heading)\n")
        self.assertEqual(lint(self.root), [])
        self.assertEqual(lint(ROOT), [])

    def test_missing_required_file(self):
        (self.root / "references/review.md").unlink()
        self.assertIn("Missing references/review.md", lint(self.root))

    def test_broken_link_and_anchor(self):
        self.write("references/review.md", "[Missing](missing.md)\n[Bad anchor](delivery.md#absent)\n")
        errors = lint(self.root)
        self.assertTrue(any("unresolved local link missing.md" in error for error in errors))
        self.assertTrue(any("unresolved heading delivery.md#absent" in error for error in errors))

    def test_platform_syntax_in_generic_reference(self):
        for syntax in ("gh pr ready", "glab mr list", "az boards work-item show",
                       "Closes #123", "Fixes owner/repo#456", "Projects v2", "Backlog Properties"):
            with self.subTest(syntax=syntax):
                self.write("references/review.md", f"# Example\n\n{syntax}\n")
                self.assertTrue(any("platform syntax" in error for error in lint(self.root)))

    def test_platform_syntax_allowed_in_adapter(self):
        self.write("adapters/github.md", "gh pr ready\nCloses #123\nProjects v2\n")
        self.write("references/review.md", "Review GitHub, GitLab and Azure DevOps PRs/MRs.\n")
        self.assertEqual(lint(self.root), [])


if __name__ == "__main__":
    unittest.main()
