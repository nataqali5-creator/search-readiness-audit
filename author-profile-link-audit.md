# How to check an author’s LinkedIn link after a site update

By [Nataq Ali](https://www.linkedin.com/in/nataq-ali-seo/) · SEO, AEO & GEO Specialist

A site footer can keep the correct LinkedIn link even when an article byline points to the wrong person. A count of matching links across the whole page can miss that mistake.

## Reproduce the problem

Save this fictional example as `byline.html`.

```html
<!doctype html>
<html lang="en">
<title>Delivery guide</title>
<article>
  <h1>Delivery guide</h1>
  <p>By <a href="/people/alex-old/">Alex</a></p>
</article>
<footer><a href="/people/alex/">Alex</a></footer>
</html>
```

From the project directory run

```sh
python audit.py byline.html --page-url https://example.org/guide/ --target-url https://example.org/people/alex/
```

Look for the exact destination in `target_link_observations`. The one matching link belongs to the footer. Change the byline to `/people/alex/` and run the same command again. This fixture should now have two matches.

## Check a real byline

1. Confirm the author’s preferred public profile URL with the author.
2. Save the article HTML and repeat the check with the article URL and preferred profile URL.
3. Open the byline link on the live page. Record the final destination and confirm the person’s name and professional details. A redirect or tracking parameter can explain an exact match count of zero.
4. If the byline and footer disagree, check which template supplies each link. Retest a second article by the same author after fixing a shared template.

## Example audit record

| Field | Before | After |
| --- | --- | --- |
| Byline href | `/people/alex-old/` | `/people/alex/` |
| Footer href | `/people/alex/` | `/people/alex/` |
| Page-wide exact matches | 1 | 2 |
| Byline matches the intended URL | No | Yes |
| Live destination | Untested | Untested |

For a live audit, also record the check date, article URL, final profile URL and any sign-in barrier. If the profile is hidden behind a sign-in screen, leave the identity check open.

[Return to Search Readiness Audit](README.md)
