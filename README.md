# Search Readiness Audit

An offline HTML inspection utility and manual worksheet for SEO, answer engine optimization (AEO), and generative engine optimization (GEO). The goal is to make an audit easier to reproduce, not to manufacture a ranking score.

## Start here

1. Save the HTML of a page you are authorized to inspect as `page.html` (UTF-8).
2. Install Python 3.9 or newer. No third-party packages are required.
3. Run the checker from the folder containing the script:

```sh
python audit.py page.html
```

The JSON report records the title, description, language, canonical declarations, robots directives, headings, links, and count of JSON-LD scripts. Review flags are prompts for investigation, not errors by themselves.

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

- [AI citation and search visibility audit worksheet](ai-citation-audit-worksheet.md): record query, platform, actual citation URL, identity match, index evidence and comparable observations. Includes a CSV-ready header.
- [Sitemap release checklist](sitemap-release-checklist.md): review and verify public canonical URLs before and after a release.
- [AI citation evidence log (web version)](https://nataqali5-creator.github.io/ai-search-evidence-log-template.html): a short source-verification and entity-match workflow.
- [Google AI Overviews readiness checklist](https://nataqali5-creator.github.io/google-ai-overviews-readiness-checklist.html): a companion editorial and technical checklist grounded in Google Search documentation.
- [Published professional resource hub](https://nataqali5-creator.github.io/): practical guides, audit scoping worksheet and documented case-study method.

## Limitations

This tool reads a local file. It does not fetch websites, execute scripts, inspect HTTP headers, evaluate robots.txt, validate structured data, check indexing, or predict AI citations. A missing canonical or multiple H1 elements is not automatically a ranking issue. Confirm important findings with appropriate search engine tools. Keep private or customer data out of public reports.

## Maintainer

Professional context: [Nataq Ali — SEO, AEO & GEO Specialist](https://www.linkedin.com/in/nataq-ali-seo/).

This repository is a self-published educational resource, not an independent endorsement or a guarantee of search visibility.
