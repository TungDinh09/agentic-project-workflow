from scripts.lint.rules.docs.order_prefix import OrderPrefixRule
from scripts.tests.lint.helpers import RuleTestCase


class OrderPrefixTest(RuleTestCase):
    rule = OrderPrefixRule()

    def test_prefixed_names_and_readme(self):
        self.assertValid({"docs/README.md": "", "docs/01-a/README.md": "", "docs/01-a/02-b.md": ""})

    def test_outside_docs_is_ignored(self):
        self.assertValid({"notes/plain.md": "", "x/docs/plain.md": ""})

    def test_file_without_prefix(self):
        self.assertViolations(
            {"docs/scope.md": ""}, ["docs/scope.md: [prefix] file is missing the NN- prefix"]
        )

    def test_folder_is_reported_once(self):
        self.assertViolations(
            {"docs/intro/01-a.md": "", "docs/intro/02-b.md": ""},
            ["docs/intro/: [prefix] folder is missing the NN- prefix"],
        )
