"""[docs-image] Do not put images in docs/.

Why:       images live in assets/docs/, in a tree mirroring the Markdown paths.
Passes:    assets/docs/01-intro/02-scope/01-map.png.
Violation: docs/01-intro/map.png.
Limits:    images are recognised by extension (core/config.py); the tree inside
           assets/docs/ is not checked.
"""
from collections.abc import Iterator
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.core.config import IMAGE_EXTENSIONS
from scripts.lint.core.source import SourceFile
from scripts.lint.core.violation import Violation


class ImageLocationRule(Rule):
    """Report image files located in docs/.

    Examples:
        >>> source = SourceFile(Path("docs/01-map.png"), "docs/01-map.png")
        >>> ImageLocationRule().applies_to(source)
        True
        >>> [v.format() for v in ImageLocationRule().check(source, Path("."))]
        ['docs/01-map.png: [docs-image] images belong in assets/docs/']
    """

    id = "docs-image"
    summary = "Images do not live in docs/."

    def applies_to(self, source: SourceFile) -> bool:
        return source.parts[0] == "docs" and source.path.suffix.lower() in IMAGE_EXTENSIONS

    def check(self, source: SourceFile, root: Path) -> Iterator[Violation]:
        yield self.violation(source.rel_path, "images belong in assets/docs/")
