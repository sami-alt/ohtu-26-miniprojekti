import re
from werkzeug.datastructures import MultiDict
from entities.search_query import SearchQuery
from repositories.reference_type_repository import get_field_count, get_field_types


def filters_from_args(args: MultiDict[str, str]) -> list[tuple[str, str]]:
    """Field/value pairs sent by the search form."""
    return list(zip(args.getlist("field"), args.getlist("value")))


def filled_filters(filters: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Filters that narrow the search, so pairs with an empty field or value are dropped."""
    return [
        (field.strip(), value.strip())
        for field, value in filters
        if field.strip() and value.strip()
    ]


def filters_to_args(filters: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Query string arguments that repeat the given search in another URL."""
    return {
        "field": [field for field, _ in filters],
        "value": [value for _, value in filters],
    }


# field:"quoted value", field:value, "quoted value" or a plain word
# First, optionally normal chars with :, then either quoted or non-whitespace chars
QUERY_TOKEN_REGEX = re.compile(r'(?:(\w+):)?(?:"([^"]*)"?|(\S*))')

SOURCE_FIELDS = ("type", "citation_key")


def search_fields() -> list[str]:
    """Fields a search can be narrowed to with a field:value prefix."""
    fields = set(get_field_types()).union(SOURCE_FIELDS)
    return sorted(fields, key=get_field_count)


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


def query_from_args(args: MultiDict[str, str]) -> SearchQuery:
    """Take request.args and turn it into a SearchQuery object.

    Field filters are sent as repeated ?field=...&value=... pairs,
    other query string arguments are treated as terms.
    """
    pairs = [
        (field, value)
        for field, values in args.lists()
        # "field" and "value" are handled separately below
        if field not in ("field", "value")
        for value in values
    ]
    pairs += zip(args.getlist("field"), args.getlist("value"))

    search = SearchQuery()
    for field, value in pairs:
        field, value = field.strip(), value.strip()
        if field and value:
            search.field_filters.append((field, value))
        elif value:
            search.terms.append(value)
    return search
