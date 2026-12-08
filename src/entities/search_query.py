from dataclasses import dataclass, field

from entities.tag import is_tag_equal


@dataclass
class SearchQuery:
    """Search query representation.

    Terms are plain words that don't target any specific field.
    Field filters are (field, value) pairs that target a specific field.
    """

    terms: list[str] = field(default_factory=list)
    field_filters: list[tuple[str, str]] = field(default_factory=list)

    def is_empty(self) -> bool:
        return not self.terms and not self.field_filters

    def filters_by_tag(self, tag: str) -> bool:
        return any(
            filter_field == "tag" and is_tag_equal(filter_value, tag)
            for filter_field, filter_value in self.field_filters
        )
