from dataclasses import dataclass, field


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

    def describe(self) -> str:
        field_filters = [f"{field}: {value}" for field, value in self.field_filters]
        return ", ".join([*self.terms, *field_filters])

    def __str__(self) -> str:
        return self.describe()
