"""Inspect saved HTML for reproducible search-readiness evidence (Python 3.9+)."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit


def is_http_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return False
    try:
        u = urlsplit(value)
        # Reading port also detects invalid ports.
        _ = u.port
        return bool(u.scheme.lower() in ("http", "https") and u.hostname
                    and u.username is None and u.password is None)
    except ValueError:
        return False


def resolve_http(href, base):
    if not href or not href.strip():
        return None
    try:
        candidate = urljoin(base or "", href.strip())
        return candidate if is_http_url(candidate) else None
    except ValueError:
        return None


def reject_nonstandard_constant(value):
    raise ValueError("Non-JSON constant: " + value)


def declared_types(value):
    """Collect literal @type strings, not a schema or JSON-LD conformance check."""
    found = set()
    pending = [value]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            types = node.get("@type", [])
            if isinstance(types, str):
                found.add(types)
            elif isinstance(types, list):
                found.update(x for x in types if isinstance(x, str))
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    return sorted(found)


class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.data = {
            "title": "", "description": "", "lang": "", "canonical": [],
            "robots": [], "headings": {"h1": 0, "h2": 0, "h3": 0},
            "links": 0, "json_ld_scripts": 0,
        }
        self.in_title = False
        self.base_href = None
        self.anchor_records = []
        self.json_ld_records = []
        self.active_json_ld = None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "html":
            self.data["lang"] = a.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.data["description"] = a.get("content", "")
            elif name in ("robots", "googlebot", "bingbot"):
                self.data["robots"].append({"name": name, "content": a.get("content", "")})
        elif tag == "base" and "href" in a and self.base_href is None:
            self.base_href = a["href"]
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.data["canonical"].append(a.get("href", ""))
        elif tag in self.data["headings"]:
            self.data["headings"][tag] += 1
        elif tag == "a" and a.get("href"):
            self.data["links"] += 1
            self.anchor_records.append({"href": a["href"], "rel": a.get("rel")})
        elif tag == "script" and a.get("type", "").strip().lower() == "application/ld+json":
            self.data["json_ld_scripts"] += 1
            self.active_json_ld = []

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script" and self.active_json_ld is not None:
            self.json_ld_records.append(("".join(self.active_json_ld), True))
            self.active_json_ld = None

    def handle_data(self, data):
        if self.in_title:
            self.data["title"] += data
        if self.active_json_ld is not None:
            self.active_json_ld.append(data)

    def finish(self):
        if self.active_json_ld is not None:
            self.json_ld_records.append(("".join(self.active_json_ld), False))
            self.active_json_ld = None


def json_ld_observation(raw, closed):
    if not closed:
        return {"status": "unclosed_script", "types": []}
    try:
        value = json.loads(raw, parse_constant=reject_nonstandard_constant)
    except json.JSONDecodeError as exc:
        return {"status": "invalid_json", "types": [], "line": exc.lineno,
                "column": exc.colno}
    except (ValueError, RecursionError):
        return {"status": "invalid_or_too_deep_json", "types": []}
    if not isinstance(value, (dict, list)):
        return {"status": "json_not_object_or_array", "types": []}
    return {"status": "parsed_json", "types": declared_types(value)}


def audit(html, page_url=None, target_urls=()):
    if page_url is not None and not is_http_url(page_url):
        raise ValueError("page_url must be an absolute public HTTP(S) URL")
    target_urls = list(dict.fromkeys(target_urls))
    if any(not is_http_url(target) for target in target_urls):
        raise ValueError("Each target URL must be an absolute public HTTP(S) URL")
    parser = AuditParser()
    parser.feed(html)
    parser.close()
    parser.finish()
    d = parser.data
    flags = []
    for key in ("title", "description", "lang"):
        if not d[key].strip():
            flags.append("Missing or empty " + key)
    if not any(c.strip() for c in d["canonical"]):
        flags.append("No nonempty canonical URL found")
    if len(d["canonical"]) > 1:
        flags.append("Multiple canonical elements; inspect their consistency")
    h1 = d["headings"]["h1"]
    if h1 != 1:
        flags.append(f"Found {h1} H1 elements; review heading hierarchy")
    for robots in d["robots"]:
        tokens = robots["content"].lower().replace(",", " ").split()
        if "noindex" in tokens or "none" in tokens:
            flags.append("Index exclusion directive found for " + robots["name"])

    base = page_url
    if parser.base_href is not None:
        base = resolve_http(parser.base_href, page_url) or page_url
        if resolve_http(parser.base_href, page_url) is None:
            flags.append("Could not resolve the base href; review relative URLs")
    d["reference_page_url"] = page_url
    d["html_base_href"] = parser.base_href
    d["canonical_observations"] = []
    for href in d["canonical"]:
        resolved = resolve_http(href, base)
        observation = {
            "href": href,
            "resolved_http_url": resolved,
            "matches_supplied_page_url": resolved == page_url if resolved and page_url else None,
        }
        d["canonical_observations"].append(observation)
        if not is_http_url(href):
            flags.append("Canonical is not an absolute HTTP(S) URL; inspect declaration")
        if resolved and "#" in resolved:
            flags.append("Canonical contains a fragment; review the intended destination")
        if observation["matches_supplied_page_url"] is False:
            flags.append("Declared canonical differs from supplied page URL; inspect intent")

    d["json_ld_observations"] = [
        json_ld_observation(raw, closed) for raw, closed in parser.json_ld_records
    ]
    for i, item in enumerate(d["json_ld_observations"], 1):
        if item["status"] != "parsed_json":
            flags.append(f"JSON-LD script {i}: {item['status']}; inspect markup")

    d["target_link_observations"] = []
    for target in target_urls:
        matches = []
        for link in parser.anchor_records:
            resolved = resolve_http(link["href"], base)
            if resolved == target:
                rel = link["rel"]
                matches.append({
                    "href": link["href"],
                    "resolved_http_url": resolved,
                    "rel": rel,
                    "rel_tokens": sorted(set(rel.lower().split())) if rel else [],
                })
        d["target_link_observations"].append({
            "target_url": target, "matches_in_saved_html": len(matches), "links": matches,
        })
    d["review_flags"] = flags
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", type=Path, help="Path to a UTF-8 HTML file")
    ap.add_argument("--page-url", help="Exact public URL corresponding to the saved HTML")
    ap.add_argument("--target-url", action="append", default=[],
                    help="Report anchor href and rel for this exact HTTP(S) target; repeatable")
    args = ap.parse_args()
    try:
        html = args.html.read_text(encoding="utf-8-sig")
        result = audit(html, args.page_url, args.target_url)
    except (OSError, UnicodeError, ValueError) as exc:
        ap.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
