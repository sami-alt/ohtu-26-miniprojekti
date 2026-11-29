import unittest

from app import app
from db_helper import setup_db
from entities.reference import Reference, references_to_bibtex
from repositories.reference_repository import add_reference

CLEAN_CODE = Reference(
    "book",
    "martin2008",
    {
        "author": "Robert C. Martin",
        "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
        "publisher": "Prentice Hall",
        "year": "2008",
    },
)

GOTO_HARMFUL = Reference(
    "article",
    "dijkstra1968",
    {
        "author": "Edsger W. Dijkstra",
        "title": "Go To Statement Considered Harmful",
        "journal": "Communications of the ACM",
        "year": "1968",
        "volume": "11",
        "number": "3",
        "pages": "147--148",
    },
)


class TestBibtex(unittest.TestCase):
    def test_to_bibtex(self):
        self.assertEqual(
            CLEAN_CODE.to_bibtex(),
            "\n".join(
                [
                    "@book{martin2008,",
                    "  author = {Robert C. Martin},",
                    "  title = {Clean Code: A Handbook of Agile Software Craftsmanship},",
                    "  publisher = {Prentice Hall},",
                    "  year = {2008},",
                    "}",
                ]
            ),
        )

    def test_to_bibtex_skips_empty_fields(self):
        ref = Reference(
            "article",
            "dijkstra1968",
            {
                "author": "Edsger W. Dijkstra",
                "volume": "",
                "number": None,
            },
        )
        self.assertNotIn("volume", ref.to_bibtex())
        self.assertNotIn("number", ref.to_bibtex())

    def test_to_bibtex_escapes_latex_special_characters(self):
        bibtex = Reference(
            "book",
            "key",
            {
                "title": "100% C# & $5 snake_case",
                "note": r"\& and {NASA} are already LaTeX",
            },
        ).to_bibtex()
        self.assertIn(r"title = {100\% C\# \& \$5 snake\_case},", bibtex)
        self.assertIn(r"note = {\& and {NASA} are already LaTeX},", bibtex)

    def test_references_to_bibtex(self):
        self.assertEqual(
            references_to_bibtex([CLEAN_CODE, GOTO_HARMFUL]),
            CLEAN_CODE.to_bibtex() + "\n\n" + GOTO_HARMFUL.to_bibtex() + "\n",
        )


class TestExportRoutes(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()
        self.client = app.test_client()

    def test_download_without_references_shows_message(self):
        res = self.client.get("/export/download", follow_redirects=True)
        self.assertEqual(res.request.path, "/")
        self.assertNotIn("Content-Disposition", res.headers)
        self.assertIn("No sources to export.", res.get_data(as_text=True))

    def test_export_page_escapes_html(self):
        with app.app_context():
            add_reference(
                Reference("book", "xss", {"title": "</textarea><script>alert(1)</script>"})
            )
        page = self.client.get("/export").get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;/textarea&gt;&lt;script&gt;", page)


class TestExportSearchResults(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            setup_db()
            add_reference(CLEAN_CODE)
            add_reference(GOTO_HARMFUL)
        self.client = app.test_client()

    def test_export_link_keeps_search(self):
        page = self.client.get(
            "/?field=author&value=martin&field=title&value=&action=search"
        ).get_data(as_text=True)
        self.assertIn('href="/export?field=author&amp;value=martin"', page)

    def test_export_link_without_search_exports_everything(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('href="/export"', page)

    def test_export_page_shows_only_search_results(self):
        page = self.client.get("/export?field=author&value=martin").get_data(as_text=True)
        self.assertIn("@book{martin2008,", page)
        self.assertNotIn("dijkstra1968", page)
        self.assertIn('href="/export/download?field=author&amp;value=martin"', page)

    def test_download_contains_only_search_results(self):
        bibtex = self.client.get(
            "/export/download?field=type&value=article"
        ).get_data(as_text=True)
        self.assertIn("@article{dijkstra1968,", bibtex)
        self.assertNotIn("martin2008", bibtex)

    def test_export_page_tells_how_many_sources_search_exports(self):
        page = self.client.get("/export?field=author&value=martin").get_data(as_text=True)
        self.assertIn("1 of 2 sources,", page)
        self.assertIn("filtered by author: martin.", page)
        self.assertIn('<a href="/export">Export all 2</a>', page)

    def test_export_page_without_search_tells_how_many_sources(self):
        page = self.client.get("/export").get_data(as_text=True)
        self.assertIn("2 sources", page)
        self.assertNotIn("filtered by", page)
        self.assertNotIn("Export all", page)

    def test_export_page_ignores_empty_search_fields(self):
        page = self.client.get("/export?field=author&value=+").get_data(as_text=True)
        self.assertNotIn("filtered by", page)
        self.assertIn('href="/export/download"', page)

    def test_export_page_hides_export_all_when_search_matches_everything(self):
        page = self.client.get("/export?field=author&value=e").get_data(as_text=True)
        self.assertIn("2 of 2 sources,", page)
        self.assertNotIn("Export all", page)

    def test_export_without_search_results_returns_to_search(self):
        res = self.client.get("/export?field=author&value=nobody", follow_redirects=True)
        self.assertEqual(res.request.full_path, "/?field=author&value=nobody")
        self.assertIn("No sources to export.", res.get_data(as_text=True))
