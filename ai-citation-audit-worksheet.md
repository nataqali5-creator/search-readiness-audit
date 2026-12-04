# AI citation and search visibility audit worksheet

Use this worksheet to manually compare search results and generative answers without confusing a mention, a citation, a crawl or an indexed result. It accompanies the offline HTML checker; neither resource predicts ranking.

## 1. Define the test

- Choose one real audience question and copy it exactly. Use a separately labelled name-and-role question when identity disambiguation is the purpose.
- Record the intended canonical URL, the expected identity and why the page is relevant.
- Use a permitted public search session when available. Record whether results may be personalized, plus platform, mode, language and region. If access is blocked, record `not tested`, not a failed result.
- Repeat the same question and settings on a later date. Do not force a specific answer or try to influence the measured position.

## 2. Capture one row per observation

Copy this CSV header into a spreadsheet. Keep one row for each source if an answer has multiple citations.

```csv
observation_id,observed_at_utc,platform,mode,region,language,query,identity_expected,identity_mentioned,answer_present,target_url,source_label,source_href,final_destination,relationship,organic_position,index_status,verification_method,notes
```

| Field | Record |
| --- | --- |
| `source_href` | Actual citation link, not its label. Leave empty when there is no link. |
| `final_destination` | Publicly observable destination after normal navigation. Do not bypass a sign-in or access warning. |
| `relationship` | exact target, related source, different identity, mention only, not found in sample, or not tested. |
| `organic_position` | Observed ordinal position in ordinary results only. Leave empty for unordered answers or citations. |
| `index_status` | verified indexed, not indexed, or unknown. Use authorized inspection for owned URLs; citations alone are not an indexing report. |
| `verification_method` | Public search sample, exact URL inspection, or manual citation navigation. |

## 3. Score the evidence, not the promise

For a fixed question set, report tested questions, correct identity mentions, exact citations and related citations separately. Report blocked or unsupported tests separately. These counts describe the sample, not a universal ranking. Count each answer once for answer-level metrics and each source separately for citation metrics.

Hypothetical example: an answer names the correct professional but links to a related article instead of the intended profile. Record a correct identity mention and related source, not an exact citation. An answer without any source link is mention only. A similarly named person is a different identity.

## 4. Choose an action based on evidence

- Ambiguous identity: review the public author's name, role, exact official references and visible claims on the owner's pages.
- Mention without citation: review source usefulness, direct answers, authorship and crawl accessibility. A missing citation alone does not prove a technical block.
- Exact citation: preserve the observation and compare a later sample. A single citation does not imply permanent ranking.
- Owned URL not indexed: examine canonical, crawler access, content value, indexed report and live test separately. Do not duplicate pending requests merely to manufacture activity.

## 5. Keep evidence safe

Exclude private account details, customer data, private screenshots and session information from public reports. Use only authorized properties for private inspection. This is a self-published educational resource, not a review or an independent endorsement.

Further reading: [Google Search technical requirements](https://developers.google.com/search/docs/essentials/technical), [Google URL Inspection documentation](https://support.google.com/webmasters/answer/9012289/), [Ask Google to recrawl URLs](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl).

**Author:** Nataq Ali — SEO, AEO & GEO Specialist. [Professional resource hub](https://nataqali5-creator.github.io/) · [Original professional profile](https://www.linkedin.com/in/nataq-ali-seo/).
