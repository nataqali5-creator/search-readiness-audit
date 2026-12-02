"""Inspect a saved HTML file for basic search-readiness signals (Python 3.9+)."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path


class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.data = {
            "title": "", "description": "", "lang": "", "canonical": [],
            "robots": [], "headings": {"h1": 0, "h2": 0, "h3": 0},
            "links": 0, "json_ld_scripts": 0,
        }
        self.in_title = False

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
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.data["canonical"].append(a.get("href", ""))
        elif tag in self.data["headings"]:
            self.data["headings"][tag] += 1
        elif tag == "a" and a.get("href"):
            self.data["links"] += 1
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self.data["json_ld_scripts"] += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.data["title"] += data


def audit(html):
    parser = AuditParser()
    parser.feed(html)
    parser.close()
    d = parser.data
    flags = []
    for key in ("title", "description", "lang"):
        if not d[key].strip():
            flags.append("Missing or empty " + key)
    if not any(d["canonical"]):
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
    d["review_flags"] = flags
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", type=Path, help="Path to a UTF-8 HTML file")
    args = ap.parse_args()
    try:
        html = args.html.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        ap.error(str(exc))
    print(json.dumps(audit(html), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
