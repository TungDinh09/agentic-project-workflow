"""[prefix] In docs/, files and subfolders need an NN- reading order prefix.

Why:       the 01-, 02-... prefix gives the reading order; README.md is exempt.
Passes:    docs/01-intro/README.md, docs/01-intro/02-scope.md.
Violation: docs/intro/..., docs/01-intro/scope.md.
Limits:    duplicate or skipped numbers are not checked; empty folders are not seen.
"""
import re
from collections.abc import Iterator
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation

PREFIX = re.compile(r"^\d{2}-")


class OrderPrefixRule(Rule):
    """Report folders and files in docs/ that lack the prefix.

    Examples:
        >>> path = "docs/intro/scope.md"
        >>> source = SourceFile(Path(path), path)
        >>> for v in OrderPrefixRule().check(source, Path(".")):
        ...     print(v.format())
        docs/intro/: [prefix] folder is missing the NN- prefix
        docs/intro/scope.md: [prefix] file is missing the NN- prefix
    """

    id = "prefix"
    summary = "Paths in docs/ need an NN- prefix."

    def applies_to(self, source: SourceFile) -> bool:
        return source.parts[0] == "docs"

    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        parts = source.parts
        # Every folder between "docs" and the file name. Several files in one folder
        # report it repeatedly; the runner deduplicates folder violations.
        for depth in range(1, len(parts) - 1):
            if not PREFIX.match(parts[depth]):
                folder = "/".join(parts[: depth + 1]) + "/"
                yield self.violation(folder, "folder is missing the NN- prefix")
        name = source.path.name
        if name != "README.md" and not PREFIX.match(name):
            yield self.violation(source.rel_path, "file is missing the NN- prefix")
