from scripts.lint.rules.common.links import LinksRule
from scripts.tests.lint.helpers import RuleTestCase


class LinksTest(RuleTestCase):
    rule = LinksRule()

    def test_existing_targets(self):
        text = "[a](b.md) [dir](sub) [anchor](b.md#x) [root](/b.md) [enc](c%20d.md)"
        self.assertValid({"a.md": text, "b.md": "", "c d.md": "", "sub/e.md": ""})

    def test_external_and_anchor_only(self):
        self.assertValid({"a.md": "[w](https://example.com) [m](mailto:x@y.z) [h](#intro)"})

    def test_links_in_code_are_ignored(self):
        self.assertValid({"a.md": "`[x](no.md)`\n```\n[y](no.md)\n```\n"})

    def test_missing_targets_are_each_reported(self):
        self.assertViolations(
            {"a.md": "ok\n[x](no.md) ![i](no.md)"},
            [
                "a.md:2: [link] does not exist: no.md",
                "a.md:2: [link] does not exist: no.md",
            ],
        )
