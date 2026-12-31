"""Static skill checks; PyYAML is a development-only dependency."""
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPECIALISTS = (
    "backlog-create", "backlog-burn", "bug-create", "bug-fix",
    "code-review", "product-test",
)
REQUIRED_FILES = (
    "references/shared.md", "references/record-item.md",
    "references/implement-work-item.md",
    "references/deliver-change.md",
    "references/release-task.md",
    "adapters/github.md",
    "adapters/gitlab.md", "adapters/azure-devops.md",
    "evals/scenarios.md",
)

# Detect concrete platform representations, not platform names or generic PR/MR terms.
PLATFORM_SYNTAX = re.compile(
    r"\b(?:gh|glab)[ \t]+(?:api|pr|mr|issue|project|repo|release|workflow|auth)\b"
    r"|\baz[ \t]+(?:boards|repos|devops)\b"
    r"|\b(?:clos(?:e|es)|fix(?:es)?|resolv(?:e|es))\s+(?:[\w.-]+/[\w.-]+)?#\d+\b"
    r"|\bProjects v2\b",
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


# Scoped inline Markdown checks, not a full Markdown parser.
INLINE_LINK = re.compile(
    r"\]\(([^)\s]+)(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'))?[ \t]*\)"
)
INBOUND_DOCS = {
    "README.md": ("SKILL.md",),
    "t3-workflow/work-item-dispatcher/README.md": (
        "SKILL.md", "adapters/github.md",
    ),
}


def without_fences(text: str) -> str:
    lines = []
    fence = None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line)
        if fence is not None:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = None
            continue
        if match:
            fence = match[1]
            continue
        lines.append(line)
    return "\n".join(lines)


def local_links(doc: Path):
    for target in INLINE_LINK.findall(without_fences(doc.read_text(encoding="utf-8"))):
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        path, _, fragment = target.partition("#")
        dest = (doc.parent / path).resolve() if path else doc.resolve()
        yield target, dest, fragment


def check_link(doc: Path, target: str, dest: Path, fragment: str, root: Path) -> list[str]:
    if not dest.is_relative_to(root.resolve()) or not dest.exists():
        return [f"{doc}: unresolved local link {target}"]
    if fragment and dest.is_file() and dest.suffix == ".md":
        headings = re.findall(r"(?m)^#{1,6} (.+)$", without_fences(dest.read_text(encoding="utf-8")))
        slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
        if fragment not in slugs:
            return [f"{doc}: unresolved heading {target}"]
    return []


def lint_inbound(repo: Path, root: Path) -> list[str]:
    """Check only known repository docs' links into this skill."""
    errors = []
    for relative, required in INBOUND_DOCS.items():
        doc = repo / relative
        if not doc.is_file():
            errors.append(f"Missing inbound link source {relative}")
            continue
        seen = set()
        for target, dest, fragment in local_links(doc):
            if dest.is_relative_to(root.resolve()):
                seen.add(dest)
                errors.extend(check_link(doc, target, dest, fragment, root))
        for target in required:
            if (root / target).resolve() not in seen:
                errors.append(f"{relative}: missing inbound link to {target}")
    return errors


def source_repo_root(root: Path) -> Path | None:
    """Return the coding-kit repository root when running inside the source checkout."""
    resolved = root.resolve()
    if len(resolved.parents) < 2 or resolved.parent.name != "skills":
        return None
    candidate = resolved.parents[1]
    if (candidate / ".github" / "scripts" / "ci_scope.py").is_file():
        return candidate
    return None


def lint(root: Path) -> list[str]:
    family = [root, *(root.with_name(f"{root.name}-{name}") for name in SPECIALISTS)]
    errors = []
    for skill in family:
        errors.extend(lint_skill(skill, family))
    return errors


def lint_tree(root: Path) -> list[str]:
    repo = source_repo_root(root)
    return lint(root) + (lint_inbound(repo, root) if repo is not None else [])


def generic_docs(root: Path) -> list[Path]:
    readme = (root / "README.md").resolve()
    exempt_dirs = tuple((root / name).resolve() for name in ("adapters", "evals"))
    return [
        doc for doc in sorted(root.rglob("*.md"))
        if doc.resolve() != readme
        and not any(doc.resolve().is_relative_to(exempt) for exempt in exempt_dirs)
    ]


def lint_skill(root: Path, family: list[Path]) -> list[str]:
    entry = root / "SKILL.md"
    if not entry.is_file():
        return [f"Missing {root.name}/SKILL.md"]
    errors = lint_frontmatter(entry.read_text(encoding="utf-8"), root.name)
    for relative in REQUIRED_FILES if root == family[0] else ():
        if not (root / relative).is_file():
            errors.append(f"Missing {relative}")
    for doc in generic_docs(root):
        for number, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            match = PLATFORM_SYNTAX.search(line)
            if match:
                errors.append(
                    f"{doc.relative_to(root)}:{number}: platform syntax {match.group()!r}; "
                    "move platform-specific operations to an adapter"
                )
    for doc in sorted(root.rglob("*.md")):
        for target, dest, fragment in local_links(doc):
            owner = next((path for path in family if dest.is_relative_to(path.resolve())), root)
            errors.extend(check_link(doc, target, dest, fragment, owner))
    return errors


if __name__ == "__main__":
    issues = lint_tree(ROOT)
    if issues:
        print("\n".join(issues), file=sys.stderr)
        sys.exit(1)
    print("Agentic SDLC structure, local/inbound links and platform boundaries OK")
