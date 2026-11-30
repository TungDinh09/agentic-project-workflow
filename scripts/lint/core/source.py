"""A loaded file, handed to each rule.

Loading happens once here so rules do not read the disk repeatedly.
Only `.md` files have their content read; other files only need the path.
"""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourceFile:
    path: Path
    rel_path: str
    text: str | None = None
    decode_error: UnicodeDecodeError | None = None

    @property
    def parts(self) -> tuple[str, ...]:
        """Components of the relative path, for example ('docs', '01-a.md')."""
        return tuple(self.rel_path.split("/"))


def load_source(path: Path, root: Path) -> SourceFile:
    """Load a file located inside `root`.

    A readable `.md` file has `text`; if it is not UTF-8, `text` is None and
    `decode_error` is set. Other file types are not read, so both are None.

    Examples:
        Image files are not read, so this runs even though the file does not exist:

        >>> root = Path("repo")
        >>> source = load_source(root / "docs" / "map.png", root)
        >>> source.rel_path
        'docs/map.png'
        >>> source.parts
        ('docs', 'map.png')
        >>> source.text is None
        True
    """
    rel_path = path.relative_to(root).as_posix()
    if path.suffix.lower() != ".md":
        return SourceFile(path, rel_path)
    try:
        return SourceFile(path, rel_path, text=path.read_bytes().decode("utf-8"))
    except UnicodeDecodeError as error:
        return SourceFile(path, rel_path, decode_error=error)
