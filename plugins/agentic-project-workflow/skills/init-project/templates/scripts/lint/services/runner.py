"""Chain the steps: collect files, load, let each rule check, deduplicate, sort."""
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.core.config import SKIP_DIRS
from scripts.lint.core.source import load_source
from scripts.lint.core.violation import Violation
from scripts.lint.rules import ALL_RULES
from scripts.lint.services.collector import collect_files


@dataclass(frozen=True)
class RunResult:
    files_checked: int
    violations: list[Violation]


def run(targets: list[str], root: Path, rules: Sequence[Rule] = ALL_RULES) -> RunResult:
    """Check the `targets` inside `root` with `rules`.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as folder:
        ...     _ = (Path(folder) / "a.md").write_text("[x](no.md)")
        ...     result = run([], Path(folder))
        >>> result.files_checked
        1
        >>> [v.format() for v in result.violations]
        ['a.md:1: [link] does not exist: no.md']
    """
    root = root.resolve()
    files = collect_files(targets, root, SKIP_DIRS)
    violations: list[Violation] = []
    seen_folders: set[Violation] = set()
    for path in files:
        source = load_source(path, root)
        for rule in rules:
            if not rule.applies_to(source):
                continue
            for violation in rule.check(source, root):
                # A folder error is reported by many files, keep only one. File
                # errors are kept as is, even two identical ones on the same line.
                if violation.path.endswith("/"):
                    if violation in seen_folders:
                        continue
                    seen_folders.add(violation)
                violations.append(violation)
    violations.sort(key=lambda v: (v.path, v.line or 0))
    return RunResult(len(files), violations)
