import unittest

from audit import audit


class AuditTests(unittest.TestCase):
    def test_existing_fields(self):
        d = audit('<html lang="en"><title>Hello</title><meta name="description" content="Summary"><h1>One</h1></html>')
        self.assertEqual(d["title"], "Hello")
        self.assertEqual(d["description"], "Summary")
        self.assertEqual(d["headings"]["h1"], 1)

    def test_exact_canonical(self):
        d = audit('<link rel="canonical" href="https://example.org/a/">',
                  "https://example.org/a/")
        self.assertTrue(d["canonical_observations"][0]["matches_supplied_page_url"])

    def test_relative_canonical(self):
        d = audit('<link rel="canonical" href="/a">',
                  "https://example.org/a/")
        x = d["canonical_observations"][0]
        self.assertEqual(x["resolved_http_url"], "https://example.org/a")
        self.assertFalse(x["matches_supplied_page_url"])

    def test_json_ld_nested_types(self):
        d = audit('<script type="application/ld+json">{"@type":"Article","author":{"@type":["Person","Thing"]}}</script>')
        self.assertEqual(d["json_ld_scripts"], 1)
        self.assertEqual(d["json_ld_observations"][0],
                         {"status": "parsed_json", "types": ["Article", "Person", "Thing"]})

    def test_multiple_json_ld_invalid(self):
        d = audit('<script type="application/ld+json">{"bad":}</script>'
                  '<script type="application/ld+json">{"x":NaN}</script>'
                  '<script type="application/ld+json">null</script>')
        self.assertEqual([x["status"] for x in d["json_ld_observations"]],
                         ["invalid_json", "invalid_or_too_deep_json", "json_not_object_or_array"])

    def test_unclosed_script(self):
        d = audit('<script type="application/ld+json">{}')
        self.assertEqual(d["json_ld_observations"][0]["status"], "unclosed_script")

    def test_link_rel_exact(self):
        target = "https://example.org/person/"
        d = audit('<a href="/person/" rel="UGC nofollow">A</a>'
                  '<a href="/person/">B</a><a href="/person">C</a>'
                  '<a href="/person/#bio" rel="sponsored">D</a>'
                  '<a href="/person/" rel="">E</a>',
                  "https://example.org/about", [target, target])
        found = d["target_link_observations"][0]
        self.assertEqual(found["matches_in_saved_html"], 3)
        self.assertEqual(found["links"][0]["rel_tokens"], ["nofollow", "ugc"])
        self.assertIsNone(found["links"][1]["rel"])
        self.assertEqual(found["links"][2]["rel"], "")
        self.assertEqual(len(d["target_link_observations"]), 1)

    def test_base_href_and_fragments(self):
        d = audit('<base href="https://example.org/tools/"><a href="a#top" rel="me">Link</a>',
                  "https://example.net/source", ["https://example.org/tools/a#top"])
        self.assertEqual(d["target_link_observations"][0]["matches_in_saved_html"], 1)

    def test_no_wrong_host_match(self):
        d = audit('<a href="https://example.org.evil.invalid/person/">Wrong</a>',
                  target_urls=["https://example.org/person/"])
        self.assertEqual(d["target_link_observations"][0]["matches_in_saved_html"], 0)

    def test_robots_not_rank_claim(self):
        d = audit('<meta name="googlebot" content="noindex, follow">')
        self.assertIn("Index exclusion directive found for googlebot", d["review_flags"])

    def test_reject_invalid_targets(self):
        for invalid in ("javascript:alert(1)", "https://", "https://user:pass@example.org/", "https://example.org:BAD"):
            with self.assertRaises(ValueError):
                audit("", target_urls=[invalid])


if __name__ == "__main__":
    unittest.main()
