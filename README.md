# Search Readiness Audit

An offline HTML inspection utility and manual worksheet for SEO, answer engine optimization (AEO), and generative engine optimization (GEO). The goal is to make an audit easier to reproduce, not to manufacture a ranking score.

## Start here

1. Save the HTML of a page you are authorized to inspect as `page.html` (UTF-8).
2. Install Python 3.9 or newer. No third-party packages are required.
3. Run the checker from the folder containing the script:

```sh
python audit.py page.html
```

The JSON report records the title, description, language, canonical declarations, robots directives, headings, links, and JSON-LD script observations. Review flags are prompts for investigation, not errors by themselves.

## Verify canonical declarations, structured-data syntax and exact links

The optional arguments add evidence for the exact public page represented by the saved HTML and one or more specific target URLs:

```sh
python audit.py page.html --page-url https://example.org/about/ --target-url https://example.org/profile/
```

- `canonical_observations` records the declared href, its resolved HTTP(S) URL and whether that string matches the supplied page URL. A different canonical can be intentional; this is not the Google-selected canonical.
- `json_ld_observations` identifies JSON parsing failures, including unclosed scripts, and lists literal declared `@type` strings, including nested objects. Successful parsing is not full JSON-LD or Schema.org validation.
- `target_link_observations` gives the exact matching anchor href, resolved destination and actual `rel` attribute in the saved markup. A missing attribute is `null`, an explicitly empty attribute is `""`, and values such as `nofollow ugc` are preserved. The tool never labels absence of nofollow as a guaranteed ranking signal.
- Relative hrefs are resolved using the supplied page URL and first HTML base href when usable; target matching compares the resolved URL string rather than guessing that different slashes, queries or fragments refer to the same target. No redirect is followed.

Example (hypothetical): a saved page contains `<a href="/profile/" rel="ugc nofollow">Profile</a>`. With the command above the report returns one match with rel tokens `nofollow` and `ugc`; a link to `/profile` does not match. Keep the actual report with the observation date and collection method.

Run the included regression tests:

```sh
python -m unittest -v
```

Primary references: [Google canonical declarations](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [outbound link qualification](https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links), [structured data overview](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data).

## Manual audit worksheet

| Check | Evidence to record | Action |
| --- | --- | --- |
| Accessibility | HTTP response, robots.txt, rendered text | Check whether intended public pages are accessible to relevant crawlers. |
| Indexability | Robots directives, canonical, search-console inspection | Resolve conflicting signals on intended indexable pages. |
| Answer clarity | Main heading, concise answers, supporting detail | Give a direct answer and substantiate claims with evidence. |
| Entity consistency | Public name, role, official profile links | Keep identity information accurate and consistent. |
| Structured data | Relevant, visible and accurate page facts | Validate actual markup; script count alone is not validation. |
| Measurement | Query, platform, date, cited source, observed answer | Record repeatable observations instead of promises of placement. |

## Additional audit worksheets

- [Search intent and landing page map](search-intent-page-map.md) includes four customer tasks, a five-minute review and a CSV header.

- [How can overall CTR fall when every query improves?](query-mix-audit.md)
- [Does an AI citation support the exact answer?](citation-destination-review.md)
- [Author profile link audit](author-profile-link-audit.md) shows how a correct footer link can mask a broken byline. Includes a small HTML example and a before-and-after check.
- [AI citation and search visibility audit worksheet](ai-citation-audit-worksheet.md): record query, platform, actual citation URL, identity match, index evidence and comparable observations. Includes a CSV-ready header.
- [Sitemap release checklist](sitemap-release-checklist.md): review public canonical URLs and use the [static-site release verifier](site_release.py) to test a trusted local HTML/XML snapshot for exact canonicals, indexing directives, unreachable pages, internal fragments and optional author IDs.
- [AI citation evidence log (web version)](https://nataqali5-creator.github.io/ai-search-evidence-log-template.html): a short source-verification and entity-match workflow.
- [Google AI Overviews readiness checklist](https://nataqali5-creator.github.io/google-ai-overviews-readiness-checklist.html): a companion editorial and technical checklist grounded in Google Search documentation.
- [Sample audit report with observed findings and acceptance checks](https://nataqali5-creator.github.io/seo-aeo-geo-audit-brief.html#sample-audit-report).
- [Published professional resource hub](https://nataqali5-creator.github.io/): practical guides, audit scoping worksheet and documented case-study method.

## Limitations

This tool reads a local file. It does not fetch websites, execute scripts, inspect HTTP headers, evaluate robots.txt, fully validate structured data or model browser HTML error recovery, check indexing, resolve redirects, or predict AI citations. A saved source file can differ from the live rendered page; inspect both where relevant. Supply only public, non-sensitive URLs. A missing canonical or multiple H1 elements is not automatically a ranking issue. Confirm important findings with appropriate search engine tools. Keep private or customer data out of public reports.

## Check product answers and their evidence

[View the Python notebook](product-answer-evaluation.ipynb) or [open it in Google Colab](https://colab.research.google.com/github/nataqali5-creator/search-readiness-audit/blob/main/product-answer-evaluation.ipynb). Run the cells to score 12 fictional questions in English and Roman Urdu. Replace the demo responses with your own to see when an answer has the right price but quotes the wrong product variant. The notebook includes the test data and uses only standard Python.

## Maintainer

Professional context: [Nataq Ali — SEO, AEO & GEO Specialist](https://www.linkedin.com/in/nataq-ali-seo/).

This repository is a self-published educational resource, not an independent endorsement or a guarantee of search visibility.
