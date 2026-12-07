import re
from entities.search_query import SearchQuery
from repositories.reference_type_repository import get_field_count, get_field_types

# field:"quoted value", field:value, "quoted value" or a plain word
# First, optionally normal chars with :, then either quoted or non-whitespace chars
QUERY_TOKEN_REGEX = re.compile(r'(?:(\w+):)?(?:"([^"]*)"?|(\S*))')

SOURCE_FIELDS = ("type", "citation_key")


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
        field, quoted, word = match.groups()
        value = (quoted if quoted is not None else word).strip()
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
