"""A violation found by a rule."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Violation:
    """Immutable, comparable value: used for deduplication and for tests.

    `path` is relative to the root, posix style; folders end with `/`.
    `line` is None when the error belongs to a whole file or folder.
    """

    rule_id: str
    path: str
    message: str
    line: int | None = None

    def format(self) -> str:
        """The error line printed to the screen.

        Examples:
            >>> Violation("link", "a.md", "does not exist: b.md", line=3).format()
            'a.md:3: [link] does not exist: b.md'

            An error about a whole folder has no line number:

            >>> Violation("prefix", "docs/intro/", "folder is missing the NN- prefix").format()
            'docs/intro/: [prefix] folder is missing the NN- prefix'
        """
        location = self.path if self.line is None else f"{self.path}:{self.line}"
        return f"{location}: [{self.rule_id}] {self.message}"
