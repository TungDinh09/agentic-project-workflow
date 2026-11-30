"""[section-sign] Do not use the section sign character (code 0xA7).

Why:       the convention is to write "section 3.2" instead of this character.
Passes:    "see section 3.2"; the character inside `inline code`.
Violation: the character in text, including inside a code fence block.
Limits:    the opening and closing lines of a code fence are not checked.
"""
from collections.abc import Iterator
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation
from scripts.lint.services.markdown import iter_lines

# Written as a code number so this file does not contain the forbidden character.
SECTION_SIGN = chr(0xA7)


class SectionSignRule(Rule):
    """Report every line that contains character 0xA7.

    Examples:
        >>> source = SourceFile(Path("a.md"), "a.md", text="see " + SECTION_SIGN + " 3")
        >>> [v.format() for v in SectionSignRule().check(source, Path("."))]
        ['a.md:1: [section-sign] contains character 0xA7']
    """

    id = "section-sign"
    summary = "Do not use the section sign character 0xA7."

    def applies_to(self, source: SourceFile) -> bool:
        return source.text is not None

    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        for line in iter_lines(source.text):
            if SECTION_SIGN in line.text:
                yield self.violation(source.rel_path, "contains character 0xA7", line.number)
