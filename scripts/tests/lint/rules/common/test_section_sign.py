from scripts.lint.rules.common.section_sign import SECTION_SIGN, SectionSignRule
from scripts.tests.lint.helpers import RuleTestCase


class SectionSignTest(RuleTestCase):
    rule = SectionSignRule()

    def test_plain_wording(self):
        self.assertValid({"a.md": "see section 3.2"})

    def test_inside_inline_code_is_allowed(self):
        self.assertValid({"a.md": f"the character `{SECTION_SIGN}` is forbidden"})

    def test_in_prose_and_in_fence(self):
        text = f"line {SECTION_SIGN}\n```\n{SECTION_SIGN}\n```\n"
        self.assertViolations(
            {"a.md": text},
            [
                "a.md:1: [section-sign] contains character 0xA7",
                "a.md:3: [section-sign] contains character 0xA7",
            ],
        )
