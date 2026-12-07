import unittest

from config import app
from db_helper import DEMO_REFERENCES, seed_demo_db, setup_db
from repositories.reference_repository import get_references

class TestDbHelper(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()

    def test_seed_twice_adds_references_once(self):
        with app.app_context():
            seed_demo_db()
            seed_demo_db()
            refs = sorted(get_references(), key=lambda ref: ref.citation_key)
            expected = sorted(DEMO_REFERENCES, key=lambda ref: ref.citation_key)
            self.assertEqual(refs, expected)
