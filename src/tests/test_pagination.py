import unittest

from app import app
from db_helper import setup_db
from entities.reference import Reference
from repositories.reference_repository import add_reference


class TestPagination(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()
            for number in range(7):
                add_reference(Reference(
                    "book",
                    f"record{number}",
                    {"title": f"Matching record {number}"},
                ))
        self.client = app.test_client()

    def test_home_page_displays_the_requested_page_and_correct_navigation(self):
        response = self.client.get("/?page=2")
        page = response.get_data(as_text=True)

        self.assertIn("record5", page)
        self.assertIn("record6", page)
        self.assertNotIn("record0", page)
        self.assertIn("Page 2 of 2", page)
        self.assertIn('href="/?page=1"', page)
        self.assertNotIn("Next page", page)

    def test_search_pagination_preserves_the_query(self):
        response = self.client.get("/?q=matching&page=1")
        page = response.get_data(as_text=True)

        self.assertIn("href=\"/?q=matching&amp;page=2\"", page)

    def test_search_pagination_only_shows_matches_and_counts_match_pages(self):
        with app.app_context():
            for number in range(7):
                add_reference(Reference(
                    "book",
                    f"other{number}",
                    {"title": f"Unrelated record {number}"},
                ))

        first_page = self.client.get("/?q=matching&page=1").get_data(as_text=True)
        second_page = self.client.get("/?q=matching&page=2").get_data(as_text=True)

        self.assertIn("Page 1 of 2", first_page)
        self.assertIn("record0", first_page)
        self.assertIn("record4", first_page)
        self.assertNotIn("record5", first_page)
        self.assertNotIn("Unrelated record", first_page)

        self.assertIn("Page 2 of 2", second_page)
        self.assertIn("record5", second_page)
        self.assertIn("record6", second_page)
        self.assertNotIn("record0", second_page)
        self.assertNotIn("Unrelated record", second_page)
        self.assertNotIn("Next page", second_page)

    def test_invalid_page_redirects_to_first_page(self):
        response = self.client.get("/?page=invalid")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")

    def test_page_after_last_page_is_clamped_to_last_page(self):
        response = self.client.get("/?page=99")
        page = response.get_data(as_text=True)

        self.assertIn("Page 2 of 2", page)
        self.assertIn("record6", page)
