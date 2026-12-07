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

    def test_tags_come_in_alphabetical_order_ignoring_case(self):
        with app.app_context():
            for tag in ["zeta", "iot", "Alpha", "IoT", "beta"]:
                tagrep.add_tag_to_reference("tagged-book", tag)

            self.assertEqual(
                [tag.tag_name for tag in tagrep.get_tags_for_reference("tagged-book")],
                ["Alpha", "beta", "IoT", "iot", "zeta"],
            )

    def test_same_tag_can_be_on_many_references(self):
        with app.app_context():
            refrep.add_reference(Reference("book", "other-book", {}))
            tagrep.add_tag_to_reference("tagged-book", "python")
            tagrep.add_tag_to_reference("other-book", "python")

            self.assertEqual(
                tagrep.get_tags_for_reference("other-book"),
                [Tag("other-book", "python")],
            )

    def test_adding_existing_tag_again_keeps_one(self):
        with app.app_context():
            tagrep.add_tag_to_reference("tagged-book", "python")
            tagrep.add_tag_to_reference("tagged-book", "python")

            self.assertEqual(
                tagrep.get_tags_for_reference("tagged-book"),
                [Tag("tagged-book", "python")],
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

    def test_get_tag_counts_when_empty(self):
        with app.app_context():
            self.assertEqual(tagrep.get_tag_counts(), [])

    def test_get_tag_counts_most_used_first_then_alphabetical(self):
        with app.app_context():
            refrep.add_reference(Reference("book", "other-book", {}))
            for tag in ["python", "zeta"]:
                tagrep.add_tag_to_reference("tagged-book", tag)
            for tag in ["python", "beta", "Alpha"]:
                tagrep.add_tag_to_reference("other-book", tag)

            self.assertEqual(
                tagrep.get_tag_counts(),
                [("python", 2), ("Alpha", 1), ("beta", 1), ("zeta", 1)],
            )

    def test_get_tag_counts_counts_case_variants_as_one_tag(self):
        with app.app_context():
            refrep.add_reference(Reference("book", "other-book", {}))
            for tag in ["IoT", "iot", "Ääni"]:
                tagrep.add_tag_to_reference("tagged-book", tag)
            tagrep.add_tag_to_reference("other-book", "ääni")

            self.assertEqual(tagrep.get_tag_counts(), [("Ääni", 2), ("IoT", 1)])
