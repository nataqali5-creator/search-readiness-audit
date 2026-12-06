# Sitemap release checklist and offline URL comparison

Maintained by **Nataq Ali — SEO, AEO & GEO Specialist**. This is a self-published educational utility, not a claim that a site is indexed.

Use this companion to `audit.py` before releasing a sitemap. It reports exact URL differences between a local XML URL set and a text manifest of canonical URLs that the team expects to publish. It deliberately does not normalize slashes, case, parameters or schemes: those differences may be the issue.

## Run the static-site release verifier

For a static site with a saved directory tree and URL-set sitemap, the included [`site_release.py`](site_release.py) checks the local release without fetching any website:

```sh
python site_release.py snapshot/ snapshot/sitemap.xml --base-url https://example.org/
python site_release.py snapshot/ snapshot/sitemap.xml --base-url https://example.org/ --author-id 'https://example.org/#person'
```

The base URL must be an HTTP(S) origin ending in a slash. The snapshot must match the intended URL paths, such as `index.html`, `guide.html`, and `section/index.html` for `/section/`. Use a trusted local URL-set XML file; sitemap indexes require checking each child set separately. The optional author option checks literal Article author or ProfilePage mainEntity IDs, not full schema validity.

The JSON report separates structural findings (duplicate or unsupported sitemap URLs, missing HTML, exact canonical mismatches, index exclusion directives, JSON-LD syntax problems, missing fragments, and pages unreachable from the homepage) from same-origin destinations outside the sitemap that require review. An unlisted PDF or other intentionally unindexed resource is not automatically a broken link. Exit code 1 indicates structural findings; 0 means none were found by these checks.

On 6 December 2026, a local snapshot of the [author's public professional resource hub](https://nataqali5-creator.github.io/) returned **9 sitemap URLs, 9 HTML pages checked, 9 reachable from the homepage, and no structural findings**. This is an offline, self-published release observation, not evidence that all nine URLs are indexed. A public fetch, robots.txt, search-engine indexed record and AI citation remain separate checks.

Run the complete included regression suite with `python -m unittest -v`. Do not use this checker on untrusted local files or as a browser or search-engine substitute.

## Quick use — compare the expected URL manifest

1. Save the intended public canonical URLs (one per line) in `expected.txt`. Avoid private URLs or query strings containing sensitive information.
2. Save the sitemap as `sitemap.xml`. For a sitemap index, obtain the individual child sitemaps separately.
3. Copy the following into `compare_sitemap.py` and run `python compare_sitemap.py sitemap.xml expected.txt` with Python 3.9+.

```python
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"

def compare(sitemap, manifest):
    root = ET.parse(sitemap).getroot()
    if root.tag != NS + "urlset":
        raise ValueError("Expected a URL-set sitemap, not a sitemap index")
    locs = []
    for url in root.findall(NS + "url"):
        loc = url.findtext(NS + "loc", "").strip()
        if not loc:
            raise ValueError("URL entry is missing loc")
        locs.append(loc)
    counts = collections.Counter(locs)
    actual = set(locs)
    expected = {
        line.strip()
        for line in Path(manifest).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    }
    for title, values in (
        ("Missing expected URLs", expected - actual),
        ("Unexpected sitemap URLs", actual - expected),
        ("Duplicate sitemap URLs", {u for u, n in counts.items() if n > 1}),
    ):
        print(title + ":")
        for value in sorted(values):
            print("  " + value)
        if not values:
            print("  (none)")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python compare_sitemap.py sitemap.xml expected.txt")
    compare(sys.argv[1], sys.argv[2])
```

## Worked example

Suppose the manifest expects `https://example.org/guides/` but the sitemap includes `https://example.org/guides`. The comparison flags both strings: one missing, one unexpected. Confirm the response, redirect, canonical and internal links before changing anything. If the site intentionally preserves both variants, the manifest may need correction instead.

## Evidence checklist

| Observation | Next check |
|---|---|
| XML is valid but a URL is missing | Confirm that the page is intended for public search and is linked internally. |
| Extra URL appears | Check whether it is a redirect, duplicate, or intentionally indexed URL. |
| Duplicate URL | Remove redundant sitemap entries without altering the intended page. |
| Canonical mismatch | Inspect actual HTML and HTTP responses; choose consistent internal links and sitemap URLs. |
| Sitemap submitted but not indexed | Inspect coverage and individual URLs in an authorized search console. A sitemap is a discovery signal, not an indexing guarantee. |

This offline comparison does not fetch sites, test crawler permissions or verify indexing. Process trusted local XML only; review server responses, robots directives and actual inspection evidence separately.

## Professional context and related resources

- [Nataq Ali's original LinkedIn profile](https://www.linkedin.com/in/nataq-ali-seo/)
- [Professional identity and audit resources](https://nataqali5-creator.github.io/)

AI-assisted educational material; examples are illustrative and do not represent client results.
