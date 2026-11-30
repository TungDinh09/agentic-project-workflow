"""Collect the list of files to check."""
from collections.abc import Collection
from pathlib import Path


def collect_files(targets: list[str], root: Path, skip_dirs: Collection[str]) -> list[Path]:
    """Empty `targets` means scan all of `root`.

    `skip_dirs` only filters while walking folders; a file named explicitly is
    always checked. Paths that do not exist are ignored.

    Examples:
        >>> import tempfile
        >>> with tempfile.TemporaryDirectory() as folder:
        ...     root = Path(folder).resolve()
        ...     (root / "raw").mkdir()
        ...     _ = (root / "raw" / "b.md").write_text("")
        ...     _ = (root / "a.md").write_text("")
        ...     print([f.name for f in collect_files([], root, {"raw"})])
        ...     print([f.name for f in collect_files(["raw/b.md"], root, {"raw"})])
        ['a.md']
        ['b.md']
    """
    files: set[Path] = set()
    for target in [root / t for t in targets] if targets else [root]:
        target = target.resolve()
        if target.is_file():
            files.add(target)
        elif target.is_dir():
            files.update(
                f for f in target.rglob("*")
                if f.is_file() and not _is_skipped(f, root, skip_dirs)
            )
    return sorted(files)


def _is_skipped(path: Path, root: Path, skip_dirs: Collection[str]) -> bool:
    return any(part in skip_dirs for part in path.relative_to(root).parts)
