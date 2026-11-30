"""Pure functions for reading Markdown, shared by the rules.

This is not a full Markdown parser, only enough for the current rules.
"""
import re
from collections.abc import Iterator
from typing import NamedTuple

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
# Matches links and images: text in square brackets, target in parentheses,
# optionally followed by a title.
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


class Line(NamedTuple):
    number: int      # counted from 1
    text: str        # inline code removed
    in_fence: bool   # inside a code fence block


def iter_lines(text: str) -> Iterator[Line]:
    r"""Iterate over lines, skipping the opening and closing fence lines.

    Examples:
        Lines 2 and 4 are fence lines so they do not appear; inline code is removed:

        >>> for line in iter_lines("a `x` b\n```\ncode\n```"):
        ...     print(line)
        Line(number=1, text='a  b', in_fence=False)
        Line(number=3, text='code', in_fence=True)
    """
    in_fence = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        yield Line(number, INLINE_CODE.sub("", line), in_fence)


def find_link_targets(text: str) -> list[str]:
    """Targets of every link in a line, with angle brackets removed.

    Examples:
        >>> find_link_targets("[a](x.md) ![image](<y.png>) plain text")
        ['x.md', 'y.png']
    """
    return [match.group(1).strip("<>") for match in LINK.finditer(text)]
