"""Parent class of every rule (Strategy pattern: the runner only knows this interface)."""
from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path

from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation


class Rule(ABC):
    """One rule = one subclass = one file in `rules/`.

    id:      code printed in square brackets, for example "link".
    summary: one sentence saying what the rule requires.

    Examples:
        A minimal rule that forbids the word "TODO" in Markdown:

        >>> class NoTodoRule(Rule):
        ...     id = "no-todo"
        ...     summary = "Leave no TODO."
        ...     def applies_to(self, source):
        ...         return source.text is not None
        ...     def check(self, source, root):
        ...         if "TODO" in source.text:
        ...             yield self.violation(source.rel_path, "TODO left")
        >>> source = SourceFile(Path("a.md"), "a.md", text="TODO: finish this")
        >>> [v.format() for v in NoTodoRule().check(source, Path("."))]
        ['a.md: [no-todo] TODO left']
    """

    id: str
    summary: str

    @abstractmethod
    def applies_to(self, source: SourceFile) -> bool:
        """Whether the rule needs to look at this file."""

    @abstractmethod
    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        """Return the violations. Only called when `applies_to` is true."""

    def violation(self, path: str, message: str, line: int | None = None) -> Violation:
        return Violation(self.id, path, message, line)
