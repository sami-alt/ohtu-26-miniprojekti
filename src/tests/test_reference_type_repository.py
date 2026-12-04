from itertools import chain
import unittest

from config import app
from db_helper import setup_db
from entities.reference_type import ReferenceType
import repositories.reference_type_repository as reftyrep

class TestReferenceRepository(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()

    def test_types_exist(self):
        with app.app_context():
            types = reftyrep.get_reference_types()
            self.assertTrue(len(types))

    def test_get_type(self):
        with app.app_context():
            typ = reftyrep.get_reference_type("article")
            self.assertIsNotNone(typ)

            assert typ is not None # For type hints

            self.assertEqual(typ.name, "article")
            self.assertTrue(len(typ.required_fields))
            self.assertTrue(len(typ.optional_fields))

    def test_get_field_types(self):
        with app.app_context():
            field_types = reftyrep.get_field_types()
            comp = set(chain.from_iterable((rt.fields for rt in reftyrep.get_reference_types())))
            comp.update(("type", "citation_key"))
            self.assertCountEqual(field_types, comp)
