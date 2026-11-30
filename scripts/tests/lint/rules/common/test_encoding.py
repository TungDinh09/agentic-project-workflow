from scripts.lint.rules.common.encoding import EncodingRule
from scripts.tests.lint.helpers import RuleTestCase


class EncodingTest(RuleTestCase):
    rule = EncodingRule()

    def test_utf8_with_and_without_bom(self):
        self.assertValid({"a.md": "naïve café", "b.md": b"\xef\xbb\xbfabc"})

    def test_non_markdown_is_ignored(self):
        self.assertValid({"a.bin": b"\xff\xfe"})

    def test_invalid_bytes(self):
        self.assertViolations(
            {"a.md": b"ab\xff"},
            ["a.md: [utf8] not UTF-8 (invalid start byte at byte 2)"],
        )
