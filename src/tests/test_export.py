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
