from werkzeug.datastructures import MultiDict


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
