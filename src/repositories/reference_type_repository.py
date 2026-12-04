from functools import cache
import os
import tomllib
from itertools import chain

from entities.reference_type import ReferenceType

toml_path = os.path.join(os.path.dirname(__file__), "types.toml")
with open(toml_path, "rb") as f:
    data = tomllib.load(f)

type_dict = {
    type_name: ReferenceType(
        type_name, type_data["required"], type_data["optional"], type_data.get("display_name")
    )
    for type_name, type_data in data.items()
}

fields_set = set(chain.from_iterable(ref_typ.fields for ref_typ in type_dict.values()))
fields_set.add("type")
fields_set.add("citation_key")


@cache
def get_field_counts() -> dict[str, int]:
    """Count how many reference types have each field."""
    counts = {field: 0 for field in fields_set}
    for ref_typ in type_dict.values():
        for field in ref_typ.fields:
            counts[field] += 1
    return counts


def get_field_count(field: str) -> int:
    """Get the number of reference types that have this field."""
    return get_field_counts().get(field, 0)


def get_reference_type(name: str) -> ReferenceType | None:
    """Get a named reference type from the repository."""
    return type_dict.get(name)


def get_reference_types() -> list[ReferenceType]:
    """Get all reference types from the repository."""
    return list(type_dict.values())


def get_field_types() -> list[str]:
    """List all possible field types/names."""
    return list(fields_set)
