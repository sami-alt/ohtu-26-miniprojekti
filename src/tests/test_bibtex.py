import unittest

import bibtex
from repositories.reference_repository import Reference

class TestBibtexParser(unittest.TestCase):
    def test_parse_one(self):
        TEXT = \
        """
        @article{FooBar-230,
            author = "Åsa {"}Hessu{"} Baka",
            title = {The foo of the Bar},
            journal = {The {foo} of "the" foos},
            year = 2006,
            month = Feb
        }
        """

        ref = Reference("article", "FooBar-230", {
            "author": "Åsa \"Hessu\" Baka",
            "title": "The foo of the Bar",
            "journal": "The {foo} of \"the\" foos",
            "year": "2006",
            "month": "Feb"
        })
        res = bibtex.parse_entry(TEXT)

        self.assertEqual(res, ref)