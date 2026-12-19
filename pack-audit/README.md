# Pack Diff · compare store and feed prices

A two-pack costing PKR 900 works out to PKR 450 per item. If a feed says one item costs PKR 450, its unit economics agree but the offer is wrong. This small command-line utility checks quantity and total price separately.

Maintained by [Nataq Ali](https://www.linkedin.com/in/nataq-ali-seo/) · ecommerce search and product data.

## Run locally

Download [pack_diff.py](./pack_diff.py). It uses standard Python 3.9+ and reads two local CSV files. It does not contact a store or write to the feed.

Save the visible store offers as `page.csv`:

```csv
sku,units,price_pkr
C2,2,900
C1,1,500
```

Save the matching feed snapshot as `feed.csv`:

```csv
sku,units,price_pkr
C2,1,450
C1,1,500
```

Run `python pack_diff.py page.csv feed.csv`. Expected findings:

```
C2 | units: page=2 feed=1
C2 | price_pkr: page=900 feed=450
2 differences
```

## Read the results

Exit status 0 means the snapshots agree on the checked fields. Differences return 1. Invalid input can also exit with an error, so inspect the message before treating a failure as a catalogue discrepancy.

- Use one row per sellable SKU. Keep leading zeroes and the original letter case.
- Use plain numeric PKR totals without thousands separators. Compare the same tax basis and sale period.
- The units column counts individual pieces in the offer. It is an internal audit field, not a Merchant Center attribute.
- A missing SKU can be intentional. Confirm whether an excluded or discontinued offer belongs in the feed.

Try changing C2 in the feed to two units at PKR 900. The same run should now show zero differences. Matching exports alone cannot establish whether the source price is correct.
