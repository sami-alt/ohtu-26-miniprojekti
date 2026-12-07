from dataclasses import dataclass


@dataclass
class Tag:
    citation_key: str
    tag_name: str


def is_tag_equal(first: str, second: str) -> bool:
    return first.casefold() == second.casefold()
