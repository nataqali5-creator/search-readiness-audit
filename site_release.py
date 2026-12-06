"""Check a trusted local static-site snapshot against its XML URL-set sitemap.

No network requests are made. This is a release consistency check, not an
indexing, HTTP status, robots.txt, browser rendering or ranking test.
"""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

from audit import audit, is_http_url

NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.anchors = []
        self.base = None
        self.ld = []
        self.active = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "a":
            if a.get("name"):
                self.ids.append(a["name"])
            if a.get("href"):
                self.anchors.append(a["href"])
        if tag == "base" and a.get("href") and self.base is None:
            self.base = a["href"]
        if tag == "script" and (a.get("type") or "").strip().lower() == "application/ld+json":
            self.active = []

    def handle_data(self, data):
        if self.active is not None:
            self.active.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.active is not None:
            try:
                self.ld.append(json.loads("".join(self.active)))
            except (ValueError, RecursionError):
                pass  # audit() reports syntax separately.
            self.active = None


def origin(url):
    u = urlsplit(url)
    return u.scheme.lower(), u.netloc.lower()


def static_path(root, url):
    """Map explicit .html or directory URLs to trusted files inside root."""
    u = urlsplit(url)
    if u.query or u.fragment:
        raise ValueError("query or fragment on sitemap URL")
    raw = u.path
    if re.search(r"%(2f|5c)", raw, flags=re.IGNORECASE):
        raise ValueError("encoded slash or backslash not supported")
    decoded = unquote(raw)
    if "\\" in decoded or any(part in (".", "..") for part in decoded.split("/")):
        raise ValueError("unsafe URL path")
    if decoded.endswith("/"):
        relative = decoded.lstrip("/") + "index.html"
    elif decoded.lower().endswith((".html", ".htm")):
        relative = decoded.lstrip("/")
    else:
        raise ValueError("not an explicit static HTML or directory URL")
    try:
        candidate = (root / relative).resolve()
    except (ValueError, OSError) as exc:
        raise ValueError("unusable path") from exc
    if not candidate.is_relative_to(root):
        raise ValueError("path leaves snapshot directory")
    return candidate


def author_ids(values):
    """Literal author/mainEntity IDs on Article or ProfilePage nodes."""
    pending = list(values)
    ids = set()
    while pending:
        v = pending.pop()
        if isinstance(v, list):
            pending.extend(v)
        elif isinstance(v, dict):
            t = v.get("@type", [])
            t = [t] if isinstance(t, str) else t if isinstance(t, list) else []
            fields = []
            if any(x in t for x in ("Article", "BlogPosting", "NewsArticle")):
                fields.append(v.get("author"))
            if "ProfilePage" in t:
                fields.append(v.get("mainEntity"))
            for field in fields:
                for item in field if isinstance(field, list) else [field]:
                    if isinstance(item, dict) and isinstance(item.get("@id"), str):
                        ids.add(item["@id"])
            pending.extend(v.values())
    return sorted(ids)


def check_release(root, sitemap, base_url, author_id=None):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("snapshot directory does not exist")
    if not is_http_url(base_url) or urlsplit(base_url).path != "/" or urlsplit(base_url).query or urlsplit(base_url).fragment:
        raise ValueError("base URL must be an absolute HTTP(S) origin ending in /")
    tree = ET.parse(sitemap).getroot()
    if tree.tag != NS + "urlset":
        raise ValueError("expected a sitemap URL set; inspect child sitemaps individually")
    urls = [n.findtext(NS + "loc", "").strip() for n in tree.findall(NS + "url")]
    issues = []
    def report(kind, url, detail):
        issues.append({"kind": kind, "url": url, "detail": detail})
    for url, count in Counter(urls).items():
        if count > 1:
            report("duplicate_sitemap_url", url, count)

    pages = {}
    rows = []
    for url in dict.fromkeys(urls):
        if not is_http_url(url) or origin(url) != origin(base_url):
            report("invalid_or_outside_origin_sitemap_url", url, "expected same-origin absolute URL")
            continue
        try:
            path = static_path(root, url)
        except ValueError as exc:
            report("unsupported_or_unsafe_sitemap_path", url, str(exc))
            continue
        try:
            html = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            report("missing_or_unreadable_html", url, type(exc).__name__)
            continue
        p = PageParser()
        p.feed(html)
        p.close()
        a = audit(html, page_url=url)
        if a["canonical"] != [url]:
            report("canonical_not_exactly_declared_as_sitemap_url", url, a["canonical"])
        for directive in a["robots"]:
            tokens = directive["content"].lower().replace(",", " ").split()
            if "noindex" in tokens or "none" in tokens:
                report("index_exclusion_directive", url, directive["name"])
        if any(x["status"] != "parsed_json" for x in a["json_ld_observations"]):
            report("json_ld_parse_issue", url, a["json_ld_observations"])
        ids = author_ids(p.ld)
        if author_id is not None and author_id not in ids:
            report("expected_author_id_not_declared", url, ids)
        pages[url] = p
        rows.append({"url": url, "local_file": str(path.relative_to(root)), "canonical": a["canonical"],
                     "author_ids": ids, "json_ld": a["json_ld_observations"]})

    graph = {url: set() for url in pages}
    unlisted = set()
    for url, page in pages.items():
        try:
            base = urljoin(url, page.base) if page.base else url
            if not is_http_url(base):
                raise ValueError("base is not a usable HTTP(S) URL")
        except ValueError:
            report("unusable_html_base", url, "relative destinations could not be verified safely")
            continue
        for href in page.anchors:
            try:
                target, fragment = urldefrag(urljoin(base, href))
                if not is_http_url(target) or origin(target) != origin(base_url):
                    continue
            except ValueError:
                continue
            if target in pages:
                graph[url].add(target)
                # Ignore browser text fragments: they do not refer to an element ID.
                if fragment and ":~:text=" not in fragment and unquote(fragment) not in pages[target].ids:
                    report("missing_internal_fragment", url, href)
            elif target not in ("", base_url + "robots.txt", base_url + "sitemap.xml"):
                # A legitimate non-HTML file or intentionally unlisted page may be here.
                # Not automatically a broken link.
                unlisted.add((url, target))

    reached = set()
    if base_url in pages:
        reached.add(base_url)
        todo = deque([base_url])
        while todo:
            for target in graph[todo.popleft()]:
                if target not in reached:
                    reached.add(target)
                    todo.append(target)
        for url in sorted(set(pages) - reached):
            report("not_reached_from_homepage_by_snapshot_links", url, "review discoverability")
    else:
        report("homepage_not_in_snapshot", base_url, "cannot test homepage reachability")

    return {"sitemap_entries": len(urls), "html_pages_checked": len(pages),
            "homepage_reachable_pages": len(reached), "structural_findings": issues,
            "unlisted_internal_destinations_for_review": [
                {"source": a, "destination": b} for a, b in sorted(unlisted)
            ], "pages": rows,
            "limitations": "Trusted local HTML/XML only; no HTTP, crawler, indexing or AI citation verification."}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("sitemap", type=Path)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--author-id", help="Optional exact @id to require in Article author or ProfilePage mainEntity")
    args = ap.parse_args()
    try:
        r = check_release(args.snapshot, args.sitemap, args.base_url, args.author_id)
    except (OSError, ValueError, ET.ParseError) as exc:
        ap.error(str(exc))
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(1 if r["structural_findings"] else 0)


if __name__ == "__main__":
    main()
