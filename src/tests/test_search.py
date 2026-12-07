import unittest

from entities.search_query import SearchQuery
from search import parse_query, search_fields, toggle_tag_filter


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

    def test_tag_prefix_filters_by_tag(self):
        self.assertEqual(
            parse_query('robots tag:"machine learning"'),
            SearchQuery(terms=["robots"], field_filters=[("tag", "machine learning")]),
        )


class TestToggleTagFilter(unittest.TestCase):
    def test_adds_the_tag_after_the_rest_of_the_query(self):
        self.assertEqual(toggle_tag_filter("author:knuth", "algorithms"), "author:knuth tag:algorithms")

    def test_adds_the_tag_to_an_empty_query(self):
        self.assertEqual(toggle_tag_filter("", "algorithms"), "tag:algorithms")

    def test_quotes_a_tag_with_spaces(self):
        self.assertEqual(toggle_tag_filter("", "machine learning"), 'tag:"machine learning"')

    def test_removes_the_tag_ignoring_case_and_keeps_the_rest_as_typed(self):
        self.assertEqual(
            toggle_tag_filter('"clean  code" TAG:"Machine Learning" year:2008', "machine learning"),
            '"clean  code" year:2008',
        )

    def test_removes_every_filter_for_the_tag(self):
        self.assertEqual(toggle_tag_filter("tag:ml robots tag:ML", "ml"), "robots")

    def test_a_tag_containing_the_tag_is_a_different_tag(self):
        self.assertEqual(toggle_tag_filter("tag:mlops", "ml"), "tag:mlops tag:ml")

    def test_added_tag_parses_back_to_a_filter_for_the_same_tag(self):
        for tag in ("python", "machine learning", "C++", "10:30", "tag:x"):
            with self.subTest(tag=tag):
                self.assertTrue(parse_query(toggle_tag_filter("", tag)).filters_by_tag(tag))


class TestSearchFields(unittest.TestCase):
    def test_most_common_fields_come_first_and_ties_alphabetically(self):
        fields = search_fields()
        self.assertEqual(fields[:3], ["author", "title", "year"])
        self.assertIn("citation_key", fields)

    def test_tag_is_a_search_field(self):
        self.assertIn("tag", search_fields())
