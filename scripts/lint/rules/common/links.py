"""[link] Relative links in Markdown must point to an existing file or folder.

Why:       renaming something requires fixing every link and matching image folder.
Passes:    a link to an existing file; a web link; an anchor-only link; a link in code.
Violation: a link to a renamed or deleted file.
Limits:    does not check the anchor after #, does not check web links, does not
           understand reference-style links or paths with unencoded spaces.
"""
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote

from scripts.lint.core.base import Rule
from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation
from scripts.lint.services.markdown import find_link_targets, iter_lines

# "https:", "mailto:"... are outbound links and are not checked.
URL_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


class LinksRule(Rule):
    """Report relative links that point to something that does not exist.

    Examples:
        A web link is ignored, a link to a missing file is reported:

        >>> text = "[web](https://example.com) [x](missing.md)"
        >>> source = SourceFile(Path("a.md"), "a.md", text=text)
        >>> [v.format() for v in LinksRule().check(source, Path("."))]
        ['a.md:1: [link] does not exist: missing.md']
    """

    id = "link"
    summary = "Relative links must exist."

    def applies_to(self, source: SourceFile) -> bool:
        return source.text is not None

    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        for line in iter_lines(source.text):
            if line.in_fence:
                continue
            for target in find_link_targets(line.text):
                if self._is_broken(target, source.path.parent, root):
                    yield self.violation(
                        source.rel_path, f"does not exist: {target}", line.number
                    )

    @staticmethod
    def _is_broken(target: str, folder: Path, root: Path) -> bool:
        if URL_SCHEME.match(target) or target.startswith("#"):
            return False
        path = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path:
            return False
        # A link starting with "/" is resolved from the repository root.
        destination = root / path.lstrip("/") if path.startswith("/") else folder / path
        return not destination.exists()
