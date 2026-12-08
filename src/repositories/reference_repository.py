from collections.abc import Iterable

from sqlalchemy import text

from config import db
from entities.reference import Reference
from entities.search_query import SearchQuery
from entities.tag import is_tag_equal
import repositories.tag_repository as tagrep

REFERENCES_PER_PAGE = 5


def get_reference(citation_key: str) -> Reference | None:
    """Get a reference from the repository."""
    with db.session.begin():
        ref_query = text("SELECT reference_type FROM reference_entries WHERE citation_key = :key")

        row = db.session.execute(ref_query, {"key": citation_key}).fetchone()

        if not row:
            return None

        return Reference(
            type=row[0],
            citation_key=citation_key,
            tags=[tag.tag_name for tag in tagrep.get_tags_for_reference(citation_key)],
            fields=_get_fields(citation_key),
        )


def get_references() -> list[Reference]:
    """Get all references from the repository."""
    with db.session.begin():
        ref_query = text("SELECT reference_type, citation_key FROM reference_entries")

        return [
            Reference(
                type=row[0],
                citation_key=row[1],
                fields=_get_fields(row[1]),
                tags=[tag.tag_name for tag in tagrep.get_tags_for_reference(row[1])],
            )
            for row in db.session.execute(ref_query).fetchall()
        ]

def get_references_paginated(offset: int = 0) -> list[Reference]:
    """Get all references from ther repository."""
    with db.session.begin():
        ref_query = text(
            "SELECT reference_type, citation_key FROM reference_entries "
            "ORDER BY citation_key LIMIT :limit OFFSET :offset"
        )

        return [Reference(
            type=row[0],
            citation_key=row[1],
            fields=_get_fields(row[1]),
            tags=[tag.tag_name for tag in tagrep.get_tags_for_reference(row[1])]
        ) for row in db.session.execute(
            ref_query, {"limit": REFERENCES_PER_PAGE, "offset": offset}
        ).fetchall()]


def count_references() -> int:
    """Number of references in the repository."""
    with db.session.begin():
        query = text("SELECT COUNT(*) FROM reference_entries")
        return db.session.execute(query).scalar_one()


def get_references_matching(search: SearchQuery) -> list[Reference]:
    """Get references that contain every search term and match every field filter."""
    return [
        reference
        for reference in get_references()
        # Every term must be in some field
        if all(_contains_term(reference, search_term) for search_term in search.terms)
        # Every field filter must match the same field in the ref by value
        and all(
            _field_contains(reference, filter_field, filter_value)
            for filter_field, filter_value in search.field_filters
        )
    ]


def _contains_term(reference: Reference, search_term: str) -> bool:
    """Is the term is in any reference field, tag, or the type or citation key."""
    reference_field_values = [
        reference.type,
        reference.citation_key,
        *reference.fields.values(),
        *reference.tags,
    ]
    return _any_contains(reference_field_values, search_term)


def _field_contains(reference: Reference, filter_field_name: str, filter_field_value: str) -> bool:
    """Whether the value is in the given field of the reference.

    Tag looks for a full match, not includes or startsWith.
    """
    if filter_field_name == "tag":
        return any(is_tag_equal(tag, filter_field_value) for tag in reference.tags)
    if filter_field_name == "type":
        return (
            filter_field_value.casefold() in reference.type.casefold()
            or filter_field_value.casefold() in reference.fields.get("type", "").casefold()
        )
    if filter_field_name == "citation_key":
        return filter_field_value.casefold() in reference.citation_key.casefold()
    if reference_field_value := reference.fields.get(filter_field_name):
        return filter_field_value.casefold() in reference_field_value.casefold()

    return False


def _any_contains(reference_field_values: Iterable[str | None], filter_value: str) -> bool:
    """Whether substring is in any of the references values, ignoring case. Empty fields None."""
    filter_value = filter_value.casefold()
    return any(filter_value in value.casefold() for value in reference_field_values if value)


def get_references_by_type(ref_type: str) -> list[Reference]:
    """Get all references of type ref_type from the repository."""
    with db.session.begin():
        ref_query = text("""
        SELECT citation_key FROM reference_entries WHERE reference_type = :ref_type
        """)
        res = db.session.execute(ref_query, {"ref_type": ref_type})

        return [
            Reference(
                type=ref_type,
                citation_key=row[0],
                fields=_get_fields(row[0]),
                tags=[tag.tag_name for tag in tagrep.get_tags_for_reference(row[0])],
            )
            for row in res.fetchall()
        ]


def _get_fields(reference_key: str) -> dict[str, str]:
    """Helper function. Will not handle transactions on it's own."""
    query = text("SELECT name, value FROM reference_fields WHERE reference_key = :ref_key ")
    res = db.session.execute(query, {"ref_key": reference_key})
    return {field_row[0]: field_row[1] for field_row in res.fetchall()}


def add_reference(reference: Reference) -> None:
    """Add a reference (including it's fields and tags) to the repository."""
    with db.session.begin():
        query = text("""
            INSERT INTO reference_entries (reference_type, citation_key) VALUES (:type, :key)
        """)
        db.session.execute(query, {"type": reference.type, "key": reference.citation_key})
        _add_fields(reference.citation_key, reference.fields)
        tagrep.add_tags(reference.citation_key, reference.tags)


def _add_fields(reference_key: str, fields: dict[str, str]) -> None:
    """Helper function. Will not handle transactions on it's own."""
    query = text("""
        INSERT INTO reference_fields (reference_key, name, value) VALUES (:ref_key, :name, :value)
    """)
    for name, value in fields.items():
        db.session.execute(query, {"ref_key": reference_key, "name": name, "value": value})


def create_reference(typ: str, citation_key: str, fields: dict[str, str]) -> None:
    """Utility function. Equivalent to add_reference(Reference(typ, citation_key, fields))"""
    add_reference(Reference(typ, citation_key, fields))


def update_reference(citation_key: str, fields: dict[str, str]) -> None:
    """Add/update given fields of a reference. Other fields left as they are."""
    with db.session.begin():
        query = text("""
            INSERT INTO reference_fields (reference_key, name, value)
            VALUES (:ref_key, :name, :value)
            ON CONFLICT (reference_key, name) DO UPDATE SET value = excluded.value
        """)
        for name, value in fields.items():
            db.session.execute(
                query, {"ref_key": citation_key, "name": name, "value": value or None}
            )


def delete_reference(citation_key: str) -> None:
    """Delete a reference (including it's fields) from the repository."""
    with db.session.begin():
        query = text("DELETE FROM reference_entries WHERE citation_key = :ref_key")
        db.session.execute(query, {"ref_key": citation_key})
