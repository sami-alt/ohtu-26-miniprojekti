import os
import tomllib
from itertools import chain

from entities.reference_type import ReferenceType

toml_path = os.path.join(os.path.dirname(__file__), "types.toml")
with open(toml_path, "rb") as f:
    data = tomllib.load(f)

type_dict = {
    type_name: ReferenceType(
        type_name,
        type_data["required"],
        type_data["optional"],
        type_data.get("display_name")
    )
    for type_name, type_data in data.items()
}

fields_set = set(chain.from_iterable(ref_typ.fields for ref_typ in type_dict.values()))

_fields_count_in_types = {field: 0 for field in fields_set}
for ref_typ in type_dict.values():
    for field in ref_typ.fields:
        _fields_count_in_types[field] += 1


def get_reference_type(name: str) -> ReferenceType | None:
    """Get a named reference type from the repository."""
    return type_dict.get(name)


def get_reference_types() -> list[ReferenceType]:
    """Get all reference types from the repository."""
    return list(type_dict.values())


def get_field_types(sort_by_count: bool = False) -> list[str]:
    """List all possible field types/names."""
    if sort_by_count:
        return sorted(
            fields_set,
            key=lambda field: (-_fields_count_in_types[field], field)
        )
    return list(fields_set)
