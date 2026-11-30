from sqlalchemy import text

from config import db
from entities.tag import Tag


def add_tag_to_reference(citation_key: str, tag_name: str):
    with db.session.begin():
        tag = Tag(citation_key, tag_name)
        sql = (
            "INSERT INTO tag_entries (reference_key, tag_name) "
            "VALUES (:citation_key, :tag_name)"
        )
        db.session.execute(
            text(sql),
            {"citation_key": tag.citation_key, "tag_name": tag.tag_name},
        )


def get_tags_for_reference(citation_key: str) -> list[Tag]:
    sql = "SELECT tag_name FROM tag_entries WHERE :reference_key = reference_key"
    result = db.session.execute(text(sql), {"reference_key": citation_key})
    return [Tag(citation_key, row[0]) for row in result.fetchall()]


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
