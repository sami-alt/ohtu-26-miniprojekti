import unittest

from sqlalchemy.exc import IntegrityError

from config import db, app
from db_helper import setup_db
from entities.reference import Reference
from entities.search_query import SearchQuery
import repositories.reference_repository as refrep
import repositories.tag_repository as tagrep

class TestReferenceRepository(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()

    test_refs = [
        Reference(
            type="article",
            citation_key="smith2024",
            fields={
                "author": "Jane Smith",
                "title": "A Study of Example Systems",
                "journal": "Journal of Dummy Research",
                "year": "2024",
            },
        ),
        Reference(
            type="book",
            citation_key="doe2023",
            fields={
                "author": "John Doe",
                "title": "The Book of Examples",
                "publisher": "Example Press",
                "year": "2023",
            },
        ),
        Reference(
            type="inproceedings",
            citation_key="lee2025",
            fields={
                "author": "Alex Lee",
                "title": "An Example Conference Paper",
                "booktitle": "Proceedings of the Dummy Conference",
                "year": "2025",
            },
        ),
    ]

    def test_get_one(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            res = refrep.get_reference(self.test_refs[0].citation_key)
            self.assertEqual(res, self.test_refs[0])

    def test_get_all(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            res = refrep.get_references()
            self.assertSequenceEqual(res, self.test_refs)

    def test_count(self):
        with app.app_context():
            self.assertEqual(refrep.count_references(), 0)
            for ref in self.test_refs:
                refrep.add_reference(ref)
            self.assertEqual(refrep.count_references(), len(self.test_refs))

    def test_empty_get(self):
        with app.app_context():
            res = refrep.get_references()
            self.assertSequenceEqual(res, [])

    def test_get_by_type(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            res = refrep.get_references_by_type("article")
            cmp = filter(lambda x: x.type == "article", self.test_refs)
            self.assertSequenceEqual(res, list(cmp))

    def test_get_matching_term_searches_every_field(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            res = refrep.get_references_matching(SearchQuery(terms=["example press"]))
            self.assertEqual([ref.citation_key for ref in res], ["doe2023"])

    def test_get_matching_needs_every_term_and_filter_to_match(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            search = SearchQuery(terms=["example"], field_filters=[("year", "2025")])
            res = refrep.get_references_matching(search)
            self.assertEqual([ref.citation_key for ref in res], ["lee2025"])

    def test_get_matching_empty_search_returns_everything(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            res = refrep.get_references_matching(SearchQuery())
            self.assertEqual(len(res), len(self.test_refs))

    def test_get_matching_type_matches_source_type_and_type_field(self):
        with app.app_context():
            refrep.add_reference(Reference("mastersthesis", "virtanen2020", {
                "author": "Aino Virtanen",
                "title": "Example Thesis",
                "school": "University of Helsinki",
                "year": "2020",
                "type": "Pro gradu",
            }))
            for value in ("mastersthesis", "pro gradu"):
                search = SearchQuery(field_filters=[("type", value)])
                res = refrep.get_references_matching(search)
                self.assertEqual([ref.citation_key for ref in res], ["virtanen2020"])

    def test_get_matching_tag_filter_needs_the_whole_tag_ignoring_case(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            tagrep.add_tag_to_reference("smith2024", "Machine Learning")
            tagrep.add_tag_to_reference("doe2023", "machine")
            for value, expected in (
                ("machine learning", ["smith2024"]),
                ("MACHINE", ["doe2023"]),
                ("learn", []),
            ):
                with self.subTest(value=value):
                    search = SearchQuery(field_filters=[("tag", value)])
                    res = refrep.get_references_matching(search)
                    self.assertEqual([ref.citation_key for ref in res], expected)

    def test_get_matching_needs_every_tag_filter_to_match(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            tagrep.add_tag_to_reference("smith2024", "ml")
            tagrep.add_tag_to_reference("smith2024", "robotics")
            tagrep.add_tag_to_reference("doe2023", "ml")
            search = SearchQuery(field_filters=[("tag", "ml"), ("tag", "robotics")])
            res = refrep.get_references_matching(search)
            self.assertEqual([ref.citation_key for ref in res], ["smith2024"])

    def test_get_matching_term_also_searches_tags(self):
        with app.app_context():
            for ref in self.test_refs:
                refrep.add_reference(ref)
            tagrep.add_tag_to_reference("lee2025", "robotics")
            res = refrep.get_references_matching(SearchQuery(terms=["robot"]))
            self.assertEqual([ref.citation_key for ref in res], ["lee2025"])

    def test_add_reference_saves_its_tags(self):
        with app.app_context():
            ref = Reference("book", "tagged2024", {"title": "Tagged"}, tags=["ml", "robotics"])
            refrep.add_reference(ref)
            self.assertEqual(refrep.get_reference("tagged2024"), ref)

    def test_update(self):
        with app.app_context():
            ref = Reference(
                type="article",
                citation_key="smith2024",
                fields={
                    "author": "Jane Smith",
                    "title": "A Study of Example Systems",
                    "journal": "Journal of Dummy Research",
                    "year": "2024",
                },
            )
            refrep.add_reference(ref)
            changed_fields = {
                "author": "Tove Jansson",
                "year": "1967"
            }
            refrep.update_reference(ref.citation_key, changed_fields)
            new_ref = Reference(
                type="article",
                citation_key="smith2024",
                fields={
                    "author": "Tove Jansson",
                    "title": "A Study of Example Systems",
                    "journal": "Journal of Dummy Research",
                    "year": "1967",
                },
            )
            res = refrep.get_references()
            self.assertSequenceEqual(res, [new_ref])

    def test_delete(self):
        with app.app_context():
            ref = Reference("book", "jansson03", {
                "author": "Tove Jansson",
                "title": "Moominvalley in November",
                "publisher": "Farrar, Straus and Giroux",
                "year": "2003"
            })

            refrep.add_reference(ref)
            res = refrep.get_references()
            self.assertSequenceEqual(res, [ref])

            refrep.delete_reference(ref.citation_key)
            res = refrep.get_references()
            self.assertSequenceEqual(res, [])

    def test_key_autodelete(self):
        with app.app_context():
            ref = Reference("article", "smith2024", {
                "author": "Jane Smith",
                "title": "A Study of Example Systems",
                "journal": "Journal of Dummy Research",
                "year": "2024",
            })

            refrep.add_reference(ref)
            res = refrep.get_references()[0]
            self.assertDictEqual(res.fields, ref.fields)

            refrep.delete_reference(ref.citation_key)

            refrep.add_reference(ref)
            res = refrep.get_references()[0]
            self.assertDictEqual(res.fields, ref.fields)

            
            refrep.delete_reference("smith2024")
        
