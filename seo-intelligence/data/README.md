# Raw data snapshots

| File | Source | Pulled | Notes |
|---|---|---|---|
| gsc-queries-2026-09-09_2026-12-08.psv | Google Search Console API (URL-prefix property https://www.scrapmycarguildford.co.uk/), via the Lovable GSC connector | 11 Dec 2026 | Top 100 of 159 queries by impressions. First impression 16 Oct 2026. GSC data lags ~2–3 days. |
| gsc-pages-2026-09-09_2026-12-08.psv | as above | 11 Dec 2026 | Top 50 of 146 pages. |
| gsc-query-page-pairs-2026-09-09_2026-12-08.psv | as above | 11 Dec 2026 | Top 100 of 391 pairs. |
| semrush-uk-2026-12-11.psv | Semrush UK database (Lovable built-in access) | 11 Dec 2026 | Semrush **estimates**, not measured demand. |
| lovable-analytics-2026-10-16_2026-12-10.json | Lovable built-in analytics (published project) | 11 Dec 2026 | Visitors / pageviews / sources. |
| crawl-2026-12-11.json | Own crawl of all 297 sitemap URLs | 11 Dec 2026 | Status, title, description, canonical, H1/H2, links, JSON-LD types. |
| competitors-2026-12-11.json | Own fetch of public competitor pages | 11 Dec 2026 | Title, description, H1/H2, word count, schema types. |
| cwv-lab-2026-12-11.json | Own Playwright lab run, Moto G4 emulation, 4× CPU, ~1.6 Mbps, 150 ms RTT | 11 Dec 2026 | **Lab data only** — no CrUX field data exists yet for this origin. |

GSC totals: last 28 days (11 Nov – 8 Dec 2026) 0 clicks / 261 impressions / avg pos 70.28; last 3 months 1 click / 1,169 impressions / CTR 0.09% / avg pos 60.95.
URL Inspection (10 key URLs): all "Submitted and indexed", Google-selected canonical = declared canonical.
Sitemap: submitted 16 Oct 2026, last read 30 Nov 2026, 297 submitted, 0 errors.
