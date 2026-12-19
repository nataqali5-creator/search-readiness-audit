"""Compare two UTF-8 catalogue snapshots. Run with Python 3.9+."""
import csv
import sys
from decimal import Decimal
from pathlib import Path

def read(path):
    out = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            sku = row["sku"].strip()
            if not sku or sku in out:
                raise ValueError(f"Missing or duplicate SKU in {path}: {sku!r}")
            units = int(row["units"])
            price = Decimal(row["price_pkr"])
            if units < 1 or not price.is_finite() or price < 0:
                raise ValueError(f"Check count or price for {sku}")
            out[sku] = units, price
    if not out:
        raise ValueError(f"No rows in {path}")
    return out

def compare(page, feed):
    for sku in sorted(page.keys() | feed.keys()):
        if sku not in page:
            yield sku, "missing on page"
        elif sku not in feed:
            yield sku, "missing in feed"
        else:
            for i, field in enumerate(("units", "price_pkr")):
                if page[sku][i] != feed[sku][i]:
                    yield sku, f"{field}: page={page[sku][i]} feed={feed[sku][i]}"

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python pack_diff.py page.csv feed.csv")
    issues = list(compare(read(sys.argv[1]), read(sys.argv[2])))
    for item in issues:
        print(*item, sep=" | ")
    print(f"{len(issues)} differences")
    sys.exit(1 if issues else 0)
