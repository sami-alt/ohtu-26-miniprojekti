from werkzeug.datastructures import MultiDict


def filters_from_args(args: MultiDict[str, str]) -> list[tuple[str, str]]:
    """Field/value pairs sent by the search form."""
    return list(zip(args.getlist("field"), args.getlist("value")))


def filters_to_args(filters: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Query string arguments that repeat the given search in another URL."""
    return {
        "field": [field for field, _ in filters],
        "value": [value for _, value in filters],
    }
