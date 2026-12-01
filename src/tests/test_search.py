import unittest

from werkzeug.datastructures import MultiDict

from search import filled_filters, filters_from_args, filters_to_args


class TestSearchArgs(unittest.TestCase):
    def test_filters_from_args_pairs_fields_with_values(self):
        args = MultiDict([
            ("field", "author"),
            ("value", "martin"),
            ("action", "search"),
            ("field", "year"),
            ("value", "2008"),
        ])
        self.assertEqual(
            filters_from_args(args),
            [("author", "martin"), ("year", "2008")],
        )

    def test_filters_survive_round_trip_through_args(self):
        filters = [("author", "martin"), ("title", "clean code"), ("author", "robert")]
        self.assertEqual(filters_from_args(MultiDict(filters_to_args(filters))), filters)

    def test_no_filters_give_no_args(self):
        self.assertEqual(filters_to_args([]), {"field": [], "value": []})

    def test_filled_filters_drop_empty_pairs_and_strip_spaces(self):
        filters = [("author", " martin "), ("title", ""), ("", "2008"), ("year", "  ")]
        self.assertEqual(filled_filters(filters), [("author", "martin")])
