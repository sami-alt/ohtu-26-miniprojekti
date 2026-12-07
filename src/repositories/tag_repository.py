from collections.abc import Iterable

from sqlalchemy import text

from config import db
from entities.tag import Tag


def add_tag_to_reference(citation_key: str, tag_name: str):
    """Tag reference. Adding tag it already has does nothing."""
    with db.session.begin():
        add_tags(citation_key, [tag_name])


def add_tags(citation_key: str, tag_names: Iterable[str]) -> None:
    """Helper function. Will not handle transactions on it's own.
    Tags the reference already has are skipped."""
    sql = text(
        "INSERT INTO tag_entries (reference_key, tag_name) "
        "VALUES (:citation_key, :tag_name) "
        "ON CONFLICT (reference_key, tag_name) DO NOTHING"
    )
    for tag_name in tag_names:
        db.session.execute(sql, {"citation_key": citation_key, "tag_name": tag_name})


def get_tags_for_reference(citation_key: str) -> list[Tag]:
    """Tags in alphabetical order, ignoring case. Case only breaks ties like IoT/iot."""
    sql = (
        "SELECT tag_name FROM tag_entries WHERE :reference_key = reference_key "
        "ORDER BY tag_name COLLATE NOCASE, tag_name"
    )
    result = db.session.execute(text(sql), {"reference_key": citation_key})
    return [Tag(citation_key, row[0]) for row in result.fetchall()]


def get_tag_counts() -> list[tuple[str, int]]:
    """Tags with how many references have them, most used first, then alphabetical.
    Differences by case (IoT/iot) ignored."""
    sql = (
        "SELECT MIN(tag_name) AS name, COUNT(DISTINCT reference_key) AS uses "
        "FROM tag_entries GROUP BY casefold(tag_name) "
        "ORDER BY uses DESC, casefold(name)"
    )
    return [(row.name, row.uses) for row in db.session.execute(text(sql))]


def delete_tag_from_reference(citation_key: str, tag_name: str) -> None:
    sql = (
        "DELETE FROM tag_entries "
        "WHERE reference_key = :citation_key AND tag_name = :tag_name"
    )
    with db.session.begin():
        db.session.execute(
            text(sql),
            {"citation_key": citation_key, "tag_name": tag_name},
        )
