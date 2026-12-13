"""Static skill checks; PyYAML is a development-only dependency."""
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "references/backlog.md", "references/implementation.md",
    "references/review.md", "references/delivery.md",
    "references/coordinator.md", "adapters/github.md",
    "adapters/gitlab.md", "adapters/azure-devops.md",
    "adapters/github-backlog-import.md", "evals/scenarios.md",
)

# Detect concrete platform representations, not platform names or generic PR/MR terms.
PLATFORM_SYNTAX = re.compile(
    r"\b(?:gh|glab)[ \t]+(?:api|pr|mr|issue|project|repo|release|workflow|auth)\b"
    r"|\baz[ \t]+(?:boards|repos|devops)\b"
    r"|\b(?:clos(?:e|es)|fix(?:es)?|resolv(?:e|es))\s+(?:[\w.-]+/[\w.-]+)?#\d+\b"
    r"|\b(?:Backlog Properties|Projects v2)\b",
    re.IGNORECASE,
)


def lint_frontmatter(text: str, expected_name: str) -> list[str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return ["SKILL.md: missing opening YAML frontmatter delimiter"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return ["SKILL.md: missing closing YAML frontmatter delimiter"]
    try:
        metadata = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as exc:
        return [f"SKILL.md: invalid YAML frontmatter: {exc}"]
    if not isinstance(metadata, dict):
        return ["SKILL.md: frontmatter must be a mapping"]
    errors = []
    name = metadata.get("name")
    if name != expected_name or not re.fullmatch(
        r"[a-z0-9]+(?:-[a-z0-9]+)*", expected_name
    ) or len(expected_name) > 64:
        errors.append("SKILL.md: name must match the skill directory and valid skill name")
    description = metadata.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        errors.append("SKILL.md: description must be a nonempty string of at most 1024 characters")
    return errors


def lint(root: Path) -> list[str]:
    entry = root / "SKILL.md"
    if not entry.is_file():
        return ["Missing SKILL.md"]
    errors = lint_frontmatter(entry.read_text(encoding="utf-8"), root.name)
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"Missing {relative}")
    for doc in [entry, *sorted((root / "references").rglob("*.md"))]:
        for number, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            match = PLATFORM_SYNTAX.search(line)
            if match:
                errors.append(
                    f"{doc.relative_to(root)}:{number}: platform syntax {match.group()!r}; "
                    "move platform-specific operations to an adapter"
                )
    for doc in sorted(root.rglob("*.md")):
        body = re.sub(r"(?ms)^[ \t]*\x60{3}[^\n]*\n.*?^[ \t]*\x60{3}[ \t]*$", "", doc.read_text(encoding="utf-8"))
        for target in re.findall(r"\]\(([^\s)]+)\)", body):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            path, _, fragment = target.partition("#")
            dest = (doc.parent / path).resolve() if path else doc
            if not dest.is_relative_to(root.resolve()) or not dest.exists():
                errors.append(f"{doc.relative_to(root)}: unresolved local link {target}")
            elif fragment and dest.is_file() and dest.suffix == ".md":
                headings = re.findall(r"(?m)^#{1,6} (.+)$", dest.read_text(encoding="utf-8"))
                slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                if fragment not in slugs:
                    errors.append(f"{doc.relative_to(root)}: unresolved heading {target}")
    return errors


if __name__ == "__main__":
    issues = lint(ROOT)
    if issues:
        print("\n".join(issues), file=sys.stderr)
        sys.exit(1)
    print("Agentic SDLC structure, local links and platform boundaries OK")
