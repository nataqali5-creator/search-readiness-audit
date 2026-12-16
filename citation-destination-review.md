# Does an AI citation support the exact answer?

By [Nataq Ali](https://www.linkedin.com/in/nataq-ali-seo/) · SEO, AEO & GEO Specialist

Use one row per claim and destination. Keep a separate answer ID so that several links inside one response do not inflate the number of answers.

## Worked review

Suppose a fictional answer says “The 2 m cable includes a 20 W adapter.” The target page is the 2 m cable listing.

| Answer ID | Destination | What the source says | Target page linked? | Claim supported? |
| --- | --- | --- | --- | --- |
| A01 | 2 m cable listing | Box contains one cable only | Yes | Contradicted |
| A01 | Charger guide | Adapter sold separately for this cable | No | Contradicted |
| A02 | 1 m bundle listing | Includes adapter with the 1 m version | No | Wrong variant |
| A03 | 2 m cable listing | Page inaccessible during review | Yes, URL visible | Unverified |

Two answers show the target URL. Neither provides verified support for the claim. The inaccessible page stays unresolved.

## Review procedure

- Copy the precise claim and keep the visible link. Record the final URL separately when a redirect can be checked.
- Compare model, variant, region and date. Save the smallest passage that resolves the claim.
- If reviewers disagree, retain both readings until they agree on the relevant product and time period.
- Deduplicate by answer ID for link counts. Preserve claim-level rows for accuracy checks. Include completed answers without links in the answer log.

## Copyable CSV header

```csv
answer_id,observed_at,claim,visible_url,final_url,variant,source_passage,target_match,support_status,reviewer_notes
```

[Calculate mention and citation rates from the answer log](https://nataqali5-creator.github.io/ai-citation-rate.html)
