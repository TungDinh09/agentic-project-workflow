"""List of enabled rules. Edit here to enable, disable or add a rule."""
from scripts.lint.core.base import Rule
from scripts.lint.rules.common.encoding import EncodingRule
from scripts.lint.rules.common.links import LinksRule
from scripts.lint.rules.common.section_sign import SectionSignRule
from scripts.lint.rules.docs.image_location import ImageLocationRule
from scripts.lint.rules.docs.order_prefix import OrderPrefixRule

ALL_RULES: tuple[Rule, ...] = (
    EncodingRule(),
    SectionSignRule(),
    LinksRule(),
    ImageLocationRule(),
    OrderPrefixRule(),
)
