import unittest

from config import app
from db_helper import setup_db
from entities.reference import Reference
from entities.tag import Tag
import repositories.reference_repository as refrep
import repositories.tag_repository as tagrep


class TestTagRepository(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()
            refrep.add_reference(Reference("book", "tagged-book", {}))

    def test_get_tags_for_reference_when_empty(self):
        with app.app_context():
            self.assertEqual(tagrep.get_tags_for_reference("tagged-book"), [])

    def test_add_and_get_tags_for_reference(self):
        with app.app_context():
            tagrep.add_tag_to_reference("tagged-book", "python")
            tagrep.add_tag_to_reference("tagged-book", "testing")

            tags = tagrep.get_tags_for_reference("tagged-book")

            self.assertCountEqual(
                tags,
                [Tag("tagged-book", "python"), Tag("tagged-book", "testing")],
            )

    def test_delete_tag_from_reference(self):
        with app.app_context():
            tagrep.add_tag_to_reference("tagged-book", "python")
            tagrep.add_tag_to_reference("tagged-book", "testing")

            tagrep.delete_tag_from_reference("tagged-book", "python")

            self.assertEqual(
                tagrep.get_tags_for_reference("tagged-book"),
                [Tag("tagged-book", "testing")],
            )
