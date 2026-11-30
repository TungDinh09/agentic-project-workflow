from scripts.lint.rules.docs.image_location import ImageLocationRule
from scripts.tests.lint.helpers import RuleTestCase


class ImageLocationTest(RuleTestCase):
    rule = ImageLocationRule()

    def test_image_in_assets(self):
        self.assertValid({"assets/docs/01-a/01-map.png": b"", "docs/01-a.md": ""})

    def test_image_in_docs_any_case(self):
        self.assertViolations(
            {"docs/01-map.PNG": b""},
            ["docs/01-map.PNG: [docs-image] images belong in assets/docs/"],
        )
