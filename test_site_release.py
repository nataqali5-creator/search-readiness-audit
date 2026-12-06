import tempfile
import unittest
from pathlib import Path
from site_release import check_release, static_path

BASE = "https://example.org/"
AUTHOR = BASE + "#person"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.sitemap = self.root / "sitemap.xml"

    def tearDown(self):
        self.temp.cleanup()

    def write(self, path, url, body="", robots="index,follow", schema=None):
        import json
        if schema is None:
            schema = {"@type": "Article", "author": {"@id": AUTHOR}}
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f'<html lang="en"><head><title>Example</title><meta name="description" content="An example">'
                     f'<link rel="canonical" href="{url}"><meta name="robots" content="{robots}">'
                     f'<script type="application/ld+json">{json.dumps(schema)}</script></head><body><h1>Example</h1>{body}</body></html>', encoding="utf-8")

    def build(self, urls):
        self.sitemap.write_text(f'<urlset xmlns="{NS}">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
        return check_release(self.root, self.sitemap, BASE, AUTHOR)

    def test_valid_pages(self):
        self.write("index.html", BASE, '<a href="/guide.html#topic">Guide</a>')
        self.write("guide.html", BASE + "guide.html", '<h2 id="topic">Topic</h2>')
        r = self.build([BASE, BASE + "guide.html"])
        self.assertEqual(r["structural_findings"], [])
        self.assertEqual(r["homepage_reachable_pages"], 2)

    def test_mismatch_and_noindex(self):
        self.write("index.html", BASE + "different.html", robots="noindex")
        r = self.build([BASE])
        kinds = {x["kind"] for x in r["structural_findings"]}
        self.assertTrue({"canonical_not_exactly_declared_as_sitemap_url", "index_exclusion_directive"} <= kinds)

    def test_missing_fragment_and_orphan(self):
        self.write("index.html", BASE, '<a href="/guide.html#absent">Guide</a>')
        self.write("guide.html", BASE + "guide.html")
        self.write("other.html", BASE + "other.html")
        r = self.build([BASE, BASE + "guide.html", BASE + "other.html"])
        self.assertIn("missing_internal_fragment", {x["kind"] for x in r["structural_findings"]})
        self.assertIn("not_reached_from_homepage_by_snapshot_links", {x["kind"] for x in r["structural_findings"]})

    def test_duplicate_and_missing_file(self):
        self.write("index.html", BASE)
        r = self.build([BASE, BASE, BASE + "unknown.html"])
        self.assertIn("duplicate_sitemap_url", {x["kind"] for x in r["structural_findings"]})
        self.assertIn("missing_or_unreadable_html", {x["kind"] for x in r["structural_findings"]})

    def test_unlisted_is_review_only(self):
        self.write("index.html", BASE, '<a href="/download.pdf">Download</a><a href="https://other.example/a">External</a>')
        r = self.build([BASE])
        self.assertEqual(r["structural_findings"], [])
        self.assertEqual(len(r["unlisted_internal_destinations_for_review"]), 1)

    def test_author_mismatch(self):
        self.write("index.html", BASE, schema={"@type": "ProfilePage", "mainEntity": {"@id": BASE + "#wrong"}})
        r = self.build([BASE])
        self.assertIn("expected_author_id_not_declared", {x["kind"] for x in r["structural_findings"]})

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            static_path(self.root, BASE + "%2e%2e/private.html")
        with self.assertRaises(ValueError):
            static_path(self.root, BASE + "other%2fprivate.html")

    def test_sitemap_index_not_urlset(self):
        self.sitemap.write_text(f'<sitemapindex xmlns="{NS}"></sitemapindex>')
        with self.assertRaises(ValueError):
            check_release(self.root, self.sitemap, BASE)


if __name__ == "__main__":
    unittest.main()
