import re
from entities.search_query import SearchQuery
from entities.tag import is_tag_equal
from repositories.reference_type_repository import get_field_count, get_field_types

# field:"quoted value", field:value, "quoted value" or a plain word
# First, optionally normal chars with :, then either quoted or non-whitespace chars
QUERY_TOKEN_REGEX = re.compile(r'(?:(\w+):)?(?:"([^"]*)"?|(\S*))')

SOURCE_FIELDS = ("type", "citation_key", "tag")


def search_fields() -> list[str]:
    """Fields a search can be narrowed to with a field:value prefix, most common first."""
    fields = set(get_field_types()).union(SOURCE_FIELDS)
    return sorted(fields, key=lambda field: (-get_field_count(field), field))


def parse_query(query: str) -> SearchQuery:
    """Parse the whole search query string into separate words and field:value pairs.

    Unknown fields treated as raw search terms and empty values ignored.

    Todo: if arbitrary fields become allowed, change this to maybe assume
          that a field prefix is always a field filter, and not a search term?
    """
    fields = search_fields()
    search = SearchQuery()
    for match in QUERY_TOKEN_REGEX.finditer(query):
        field, value = _split_token(match)
        if field and field.casefold() in fields:
            if value:
                search.field_filters.append((field.casefold(), value))
            else:
                # Empty value, explicitly ignore this filter
                pass
        elif field:
            # Wasn't a known field, treat as search term
            search.terms.append(match.group(0).strip())
        elif value:
            search.terms.append(value)
        else:
            # Empty value, explicitly ignore this term
            pass
    return search


def tag_filter(tag: str) -> str:
    """Query token that filters by the tag, quoted if the tag has spaces."""
    if any(char.isspace() for char in tag):
        return f'tag:"{tag}"'
    return f"tag:{tag}"


def toggle_tag_filter(query: str, tag: str) -> str:
    """
    Does this:
    toggle_tag_filter("robots year:2008", "ml")        -> "robots year:2008 tag:ml"
    toggle_tag_filter("robots tag:ML year:2008", "ml") -> "robots year:2008"

    """
    tag_filter_spans = [
        match.span() for match in QUERY_TOKEN_REGEX.finditer(query) if _is_tag_filter(match, tag)
    ]
    if not tag_filter_spans:
        return f"{query} {tag_filter(tag)}".strip()

    kept_parts = []
    part_start = 0
    for start, end in tag_filter_spans:
        kept_parts.append(query[part_start:start])
        part_start = end
    kept_parts.append(query[part_start:])
    return " ".join(part.strip() for part in kept_parts if part.strip())


def _split_token(match: re.Match[str]) -> tuple[str | None, str]:
    """Field prefix (optional) and value of query token."""
    field, quoted, word = match.groups()
    return field, (quoted if quoted is not None else word).strip()


def _is_tag_filter(match: re.Match[str], tag: str) -> bool:
    field, value = _split_token(match)
    return field is not None and field.casefold() == "tag" and is_tag_equal(value, tag)
