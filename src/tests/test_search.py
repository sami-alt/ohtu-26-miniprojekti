import unittest

from entities.search_query import SearchQuery
from search import parse_query, search_fields


class TestParseQuery(unittest.TestCase):
    def test_field_prefix_narrows_a_word_to_that_field(self):
        self.assertEqual(
            parse_query("author:martin clean code"),
            SearchQuery(terms=["clean", "code"], field_filters=[("author", "martin")]),
        )

    def test_quotes_keep_spaces_in_a_value(self):
        self.assertEqual(
            parse_query('author:"Robert C. Martin" "clean code"'),
            SearchQuery(terms=["clean code"], field_filters=[("author", "Robert C. Martin")]),
        )

    def test_unknown_field_is_searched_as_a_plain_word(self):
        self.assertEqual(parse_query("10:30 Tips:"), SearchQuery(terms=["10:30", "Tips:"]))

    def test_field_without_value_is_ignored(self):
        self.assertTrue(parse_query("author: ").is_empty())


class TestSearchFields(unittest.TestCase):
    def test_most_common_fields_come_first_and_ties_alphabetically(self):
        fields = search_fields()
        self.assertEqual(fields[:3], ["author", "title", "year"])
        self.assertIn("citation_key", fields)
