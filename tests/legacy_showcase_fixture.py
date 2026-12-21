"""Recover the last pre-cutover templates for tests of retired Pages tooling."""
import subprocess

LEGACY_LAYOUT = "1db4e76daf226ff78c8a92021a05acaf4e5caab3"
TEMPLATES = (
    "README.md", "README.uk.md", "README.ru.md", "README.es.md",
    "README.pt-BR.md", "README.zh-CN.md",
    "docs/first-start.md", "docs/uk/first-start.md", "docs/en/first-start.md",
)


def restore_legacy_templates(repo, dest):
    for rel in TEMPLATES:
        content = subprocess.check_output(
            ["git", "show", f"{LEGACY_LAYOUT}:{rel}"], cwd=repo
        )
        (dest / rel).write_bytes(content)
