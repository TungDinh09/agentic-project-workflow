"""Print results. Agents and the Definition of Done read this format, change with care."""
from scripts.lint.services.runner import RunResult


def report(result: RunResult) -> None:
    """Print each violation, then a summary line.

    Examples:
        >>> from scripts.lint.core.violation import Violation
        >>> report(RunResult(2, [Violation("link", "a.md", "does not exist: b.md", 3)]))
        a.md:3: [link] does not exist: b.md
        --- 2 file(s), 1 violation(s)
    """
    for violation in result.violations:
        print(violation.format())
    print(f"--- {result.files_checked} file(s), {len(result.violations)} violation(s)")
