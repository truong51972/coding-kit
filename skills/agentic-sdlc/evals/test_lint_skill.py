"""Offline positive/negative fixtures for the static validator."""
from pathlib import Path
import tempfile
import unittest

from lint_skill import (
    REQUIRED_FILES,
    ROOT,
    SPECIALISTS,
    lint,
    lint_frontmatter,
    lint_inbound,
    lint_tree,
    source_repo_root,
)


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
        self.repo = Path(self.temp.name)
        self.root = self.repo / "skills" / "agentic-sdlc"
        self.root.mkdir(parents=True)
        self.write("SKILL.md", "---\nname: agentic-sdlc\ndescription: Valid\n---\n")
        for suffix in SPECIALISTS:
            name = f"agentic-sdlc-{suffix}"
            self.write(f"../{name}/SKILL.md", f"---\nname: {name}\ndescription: Valid\n---\n")
        for relative in REQUIRED_FILES:
            self.write(relative, "# Valid heading\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_family_edges(self):
        entry = self.root.parent / "agentic-sdlc-code-review" / "SKILL.md"
        body = entry.read_text()
        entry.write_text(body + "[Policy](../agentic-sdlc/references/shared.md)\n")
        self.assertEqual(lint(self.root), [])
        self.write("../other/private.md", "Outside family")
        entry.write_text(body + "[Escape](../other/private.md)\ngh pr ready\n")
        errors = lint(self.root)
        self.assertTrue(any("unresolved local link" in error for error in errors))
        self.assertTrue(any("platform syntax" in error for error in errors))
        entry.unlink()
        self.assertTrue(any("agentic-sdlc-code-review/SKILL.md" in error for error in lint(self.root)))

    def test_valid_fixture(self):
        self.write("references/shared.md", "[Valid](deliver-change.md#valid-heading)\n")
        self.assertEqual(lint(self.root), [])


    def test_missing_required_file(self):
        (self.root / "references/shared.md").unlink()
        self.assertIn("Missing references/shared.md", lint(self.root))

    def test_broken_link_and_anchor(self):
        self.write("references/shared.md", "[Missing](missing.md)\n[Bad anchor](deliver-change.md#absent)\n")
        errors = lint(self.root)
        self.assertTrue(any("unresolved local link missing.md" in error for error in errors))
        self.assertTrue(any("unresolved heading deliver-change.md#absent" in error for error in errors))

    def test_platform_syntax_in_generic_reference_or_template(self):
        for syntax in ("gh pr ready", "glab mr list", "az boards work-item show",
                       "Closes #123", "Fixes owner/repo#456", "Projects v2"):
            with self.subTest(syntax=syntax):
                self.write("references/shared.md", f"# Example\n\n{syntax}\n")
                self.assertTrue(any("platform syntax" in error for error in lint(self.root)))
        self.write("references/shared.md", "# Clean\n")
        self.write("../agentic-sdlc-product-test/templates/finding.md", "# Finding\n\nCloses #123\n")
        self.assertTrue(any("templates/finding.md:3: platform syntax" in error for error in lint(self.root)))

    def test_platform_syntax_allowed_in_adapter(self):
        self.write("adapters/github.md", "gh pr ready\nCloses #123\nProjects v2\n")
        self.write("references/shared.md", "Review GitHub, GitLab and Azure DevOps PRs/MRs.\n")
        self.assertEqual(lint(self.root), [])

    def test_titled_inline_links(self):
        self.write("references/shared.md", '[Valid](deliver-change.md#valid-heading "Title")\n')
        self.assertEqual(lint(self.root), [])
        self.write("references/shared.md", "[Missing](missing.md 'Title')\n")
        self.assertTrue(any("unresolved local link missing.md" in error for error in lint(self.root)))

    def test_fenced_headings_are_not_anchors(self):
        self.write("references/deliver-change.md", "# Real\n\n```markdown\n# False\n```\n~~~~\n# Also false\n~~~\n# Still false\n~~~~\n# After\n")
        self.write("references/shared.md", "[Real](deliver-change.md#real)\n[After](deliver-change.md#after)\n")
        self.assertEqual(lint(self.root), [])
        self.write("references/shared.md", "[False](deliver-change.md#false)\n[Still false](deliver-change.md#still-false)\n")
        errors = lint(self.root)
        self.assertEqual(sum("unresolved heading" in error for error in errors), 2)

    def write_inbound(self, relative, content):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def valid_inbound_docs(self):
        self.write_inbound("README.md", "[Skill](skills/agentic-sdlc/SKILL.md)\n")
        self.write_inbound("t3-workflow/work-item-dispatcher/README.md",
                           "[Skill](../../skills/agentic-sdlc/SKILL.md)\n"
                           "[GitHub mapping](../../skills/agentic-sdlc/adapters/github.md)\n")

    def test_inbound_valid_and_unrelated_links_ignored(self):
        self.valid_inbound_docs()
        self.write_inbound("README.md", "[Skill](skills/agentic-sdlc/SKILL.md)\n[Other](unrelated.md)\n")
        self.assertEqual(lint_inbound(self.repo, self.root), [])

    def test_inbound_broken_link_and_anchor(self):
        self.valid_inbound_docs()
        self.write_inbound("README.md", "[Skill](skills/agentic-sdlc/SKILL.md)\n"
                           "[Broken](skills/agentic-sdlc/missing.md \"Title\")\n"
                           "[Anchor](skills/agentic-sdlc/references/deliver-change.md#missing)\n")
        errors = lint_inbound(self.repo, self.root)
        self.assertTrue(any("unresolved local link" in error for error in errors))
        self.assertTrue(any("unresolved heading" in error for error in errors))

    def test_required_inbound_link_and_source(self):
        self.valid_inbound_docs()
        self.write_inbound("t3-workflow/work-item-dispatcher/README.md",
                           "[Skill](../../skills/agentic-sdlc/SKILL.md)\n")
        self.assertTrue(any("missing inbound link to adapters/github.md" in error
                            for error in lint_inbound(self.repo, self.root)))
        (self.repo / "README.md").unlink()
        self.assertIn("Missing inbound link source README.md", lint_inbound(self.repo, self.root))


    def test_source_checkout_versus_installed_skill_layout(self):
        installed_root = self.repo / ".agents" / "skills" / "agentic-sdlc"
        installed_root.mkdir(parents=True)
        (installed_root / "SKILL.md").write_text(
            "---\nname: agentic-sdlc\ndescription: Valid\n---\n", encoding="utf-8"
        )
        for suffix in SPECIALISTS:
            name = f"agentic-sdlc-{suffix}"
            p = installed_root.parent / name / "SKILL.md"
            p.parent.mkdir(parents=True)
            p.write_text(f"---\nname: {name}\ndescription: Valid\n---\n", encoding="utf-8")
        for relative in REQUIRED_FILES:
            p = installed_root / relative
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# Valid heading\n", encoding="utf-8")
        self.assertIsNone(source_repo_root(installed_root))
        self.assertEqual(lint_tree(installed_root), [])

        self.write_inbound(".github/scripts/ci_scope.py", "")
        self.assertEqual(source_repo_root(self.root), self.repo.resolve())
        self.assertTrue(any("Missing inbound link source" in err for err in lint_tree(self.root)))
        self.valid_inbound_docs()
        self.assertEqual(lint_tree(self.root), [])


class CheckoutTests(unittest.TestCase):
    def test_real_tree(self):
        self.assertEqual(lint_tree(ROOT), [])


if __name__ == "__main__":
    unittest.main()
