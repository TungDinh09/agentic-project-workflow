"""[utf8] Markdown files must be readable as UTF-8.

Why:       documentation is UTF-8; PowerShell 5.1 easily writes the wrong encoding.
Passes:    a file saved as UTF-8 (with or without BOM).
Violation: a file saved as ANSI/cp125x that contains non-ASCII letters.
Limits:    does not detect garbled text that is still valid UTF-8.
"""
from collections.abc import Iterator
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation


class EncodingRule(Rule):
    """Report Markdown files that cannot be decoded.

    Examples:
        >>> error = UnicodeDecodeError("utf-8", bytes([97, 255]), 1, 2, "invalid start byte")
        >>> source = SourceFile(Path("a.md"), "a.md", decode_error=error)
        >>> [v.format() for v in EncodingRule().check(source, Path("."))]
        ['a.md: [utf8] not UTF-8 (invalid start byte at byte 1)']
    """

    id = "utf8"
    summary = "Markdown files must be UTF-8."

    def applies_to(self, source: SourceFile) -> bool:
        return source.decode_error is not None

    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        error = source.decode_error
        yield self.violation(
            source.rel_path, f"not UTF-8 ({error.reason} at byte {error.start})"
        )
