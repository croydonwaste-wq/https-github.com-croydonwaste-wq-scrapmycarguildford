# SEO intelligence report: Scrap My Car Guildford

**Date:** 11 December 2026. **Site:** https://www.scrapmycarguildford.co.uk (Lovable, TanStack Start, behind Cloudflare).

The raw data is in `seo-intelligence/data/`, and every CSV in this folder is generated from it by `seo-intelligence/scripts/build_exports.py`.

## Status key

| Status | Meaning | Items |
|---|---|---|
| **Production** | Live on the website now | The 8 changes in section 9, published on 11 Dec 2026 (Lovable commit a6bcd87). A recrawl confirmed 297/297 pages return 200 and that 292 pages changed as intended. See `manual-indexing-plan.md`. |
| **Implemented** | Lovable draft `drft_01m9jdw0qgea5sy0wqrcxsyvsb`, accepted and published on 11 Dec 2026 | 8 changes, listed in section 9 |
| **Tested** | Checked by automated tests or a real run | vitest 636/636 after the revert. tsgo (0 errors) and the vite build passed before the revert but were not rerun afterwards. Monitor runs on 11 Dec. |
| **Preview** | Visible in the Lovable preview | The preview needs a Lovable login (HTTP 401), so it was not visually checked. The code was verified from the diff instead. |
| **Awaiting approval** | Needs the owner | See `owner-approval-register.csv` (13 items) |
| **Recommendation** | Not implemented | Sections 3–8 and `seo-implementation-backlog.csv` |
| **Unsupported** | Not possible here | Automated GSC, Semrush, GBP and AI-assistant tracking; field Core Web Vitals (no CrUX data); lead quality (no tracking) |

## 1. Website audit findings

- **Critical: the apex domain is broken.** `https://scrapmycarguildford.co.uk` serves a GoDaddy parking page (it resolves to 3.33.130.190 and 15.197.148.33 and runs a JavaScript redirect to `/lander`). `http://` on the apex returns 403. Anyone who types the bare domain never reaches the site. **Owner fix:** set up a 301 forward to `https://www.scrapmycarguildford.co.uk` in GoDaddy, or add the apex as a custom domain in Lovable.
- **The www site is technically clean.**
  - All 297 sitemap URLs return 200, each has one title and one H1, and each canonical points to itself.
  - There is no noindex, no duplicate title, description or H1, no orphan pages and no broken internal links.
  - All JSON-LD parses, every page has an og:image, and every page has 6–7 tap-to-call links.
- **234 meta descriptions are longer than 160 characters**, so Google cuts off the phone number. This is fixed in the draft.
- **44 titles are longer than 60 characters.** They use the owner-approved format, so I left them unchanged.
- **A trailing-slash URL returns 307 rather than 301.** This is platform behaviour. The canonicals are correct, so the impact is low.
- **There is no GA4 or GTM**, so leads cannot be tied to pages or searches.

## 2. Performance baseline

The full table is in `seo-performance-baseline.csv`.

- **GSC, last 3 months:** 1 click, 1,169 impressions, CTR 0.09%, average position 60.95. The first impression was on 16 October 2026.
- **GSC, last 28 days:** 0 clicks, 261 impressions, average position 70.28.
- **GSC indexing:**
  - The sitemap shows 297 URLs submitted with 0 errors.
  - URL Inspection on 10 key URLs returned "Submitted and indexed" for all of them, with Google's chosen canonical matching the declared one.
- **Lovable analytics (16 Oct – 10 Dec):**
  - 31 visitors and 287 pageviews. 252 of those pageviews are build and QA crawling on 17–18 October.
  - 2 visits came from google.com.
- **Semrush UK:** 1 ranking keyword, "scrap my car farnborough" at position 91.
- **Lab Core Web Vitals (throttled mobile):**
  - LCP 1.0–2.0 s and CLS ≤ 0.044.
  - There is no field data (CrUX) and INP was not measured.

**Interpretation:** the site is indexed but young, and most queries sit on pages 5–8. Growth will come mainly from authority and local signals (Google Business Profile, reviews and citations) and from the few pages already near page one.

## 3. Competitor findings

The data is in the `competitor-*.csv` files, fetched on 11 December 2026.

- **Who ranks:** the scrap results are dominated by national brokers. Recovery results are a mix of marketplaces and local operators.
  - **Car.co.uk:** about 3,800 words per town page, a local price table (£181–£474 as displayed), and "4.9 on Trustpilot" in the title.
  - **Scrap Car Comparison:** shows "since 2009" and money-paid-out proof.
  - **Scrap Local** and **Scrap Car Network** (a charity broker).
  - **Remove My Car:** returned 403 to an automated fetch.
  - **For recovery:** WhoCanFixMyCar, Satellite Recovery, Pinewood, Call Assist, and Checkatrade and Yell listings.
- **Our advantage:** we are a 24/7 local operator that also offers recovery and jump starts, and we take caravans, motorhomes, motorbikes and quads. The brokers do not offer recovery.
- **Their advantages:**
  - Review proof.
  - Instant valuations.
  - Price tables. We must not copy these, and the owner's rule forbids invented prices.
  - Content depth.
- **Location gaps:** the competitors' Surrey hubs list towns we do not cover. Banstead, Ewell, Oxted, Dorking, Reigate, Redhill and others are in `competitor-location-gap-analysis.csv`. **No pages should be created for them until the owner confirms they collect there.**

## 4. Keyword, geographic and service opportunities

The supporting files are `google-search-console-opportunities.csv`, `keyword-*.csv`, `geographic-opportunity-matrix.csv` and `service-location-matrix.csv`. Scores out of 100 are in `seo-opportunity-priority-matrix.csv`.

- **Near page one:**
  - "jumpstart car egham" (9.4), "jumpstart car guildford" (10.0) and "jumpstart car camberley" (11.1).
  - `/jump-start/camberley` at 20.4 and "scrap my car richmond" at 21.5.
  - The draft retitles all jump-start town pages to "Car Jump Start in {Town}".
- **Biggest demand:**
  - "scrap my car guildford": 320 a month in Semrush, KD 10.
  - "scrap my car woking": 210. "scrap my car farnborough": 170.
  - "scrap car leatherhead" and "scrap car surrey": 140 each.
  - "scrap my car near me": 6,600 (KD 45). This is won through Google Business Profile proximity and reviews.
- **Misrouting:** 10 of the top 100 queries rank on the wrong page.
  - "scrap my car {town}" queries rank on the homepage or on caravan, recovery and motorbike town pages instead of `/areas/{town}`.
  - The draft changes the "More in {town}" link to use the area anchor text.
  - For "scrap my car guildford", the `/areas` hub (34) outranks the homepage (59.7). The recommendation is to make the homepage the clear target.
- **Unserved demand:**
  - "car breakers", "salvage" and "spares and repairs" (the draft adds a spares-or-repairs FAQ).
  - Unconfirmed towns: Banstead, Ewell, Oxted, Frimley and Normandy.
- **Out of area, no action:** Brentwood, Folkestone, Fleetwood and Towcester.
- **Service coverage:** 43 towns × 5 service templates = 215 pages, plus 43 area pages. Hub pages cover the other services, which avoids thin duplicate pages.

## 5. Local SEO, GBP and entity

The supporting files are `local-seo-opportunities.csv`, `google-business-profile-audit.csv` and `business-entity-audit.csv`.

- **GBP is unverified from here:** there was no access. Every GBP check is marked "unverified". The owner needs to share the profile, or add a manager.
- **NAP on the site is consistent.** The name, 07340 749962, 24/7 hours and bank-transfer payment match the owner's facts. The landline does not appear anywhere.
- **Discrepancies for the owner:**
  - The Certificate of Destruction: the site says "always available", but the owner's notes say "on request".
  - There is no waste-carrier or licence number on the site.

## 6. AI search

See `ai-search-visibility-register.csv`.

- **Verified:**
  - robots.txt allows the major AI crawlers.
  - `/llms.txt` is served.
  - Entity, service and FAQ schema is on every page.
- **Not measured:** whether ChatGPT, Gemini, Perplexity or AI Overviews mention the business. No reliable tool is available, and I have not claimed it either way.
- **Manual check:** each month, ask each assistant "scrap my car Guildford" and "24/7 car recovery Woking" and record the answers in the register.

## 7. Technical, Core Web Vitals and internal linking

The supporting files are `technical-seo-audit.csv`, `indexing-audit.csv`, `core-web-vitals-register.csv` and `internal-linking-opportunities.csv`.

- **Lab performance is good.** Third-party hosts are Google Fonts and Elfsight (the WhatsApp widget).
- **robots.txt:** the draft adds `Disallow: /_serverFn/` and `/api/`.
- **Sitemap:** it has no `lastmod`. That is deliberate, rather than faking dates.

## 8. Conversion, leads and seasonality

The supporting files are `conversion-opportunities.csv`, `lead-quality-register.csv` and `seasonal-opportunity-calendar.csv`.

- **Leads:** these cannot be measured until GA4 is installed. I did not read customer enquiry emails, to keep customer data private.
- **Festive campaign:** live from 25 Nov to 14 Jan, and preserved.
- **Seasonal themes:** cold-weather jump starts, flooding, the March and September plate changes, and the end of the caravan season are marked as **hypotheses** until there are 12 months of data.

### Regulatory monitoring

- **ULEZ:** TfL's scrappage scheme closed to new applications on 8 September 2024. The draft explains this on 13 London-borough towns.
- **DVLA:** scrapped vehicles are reported as scrapped, not SORN, and any tax refund is automatic.
- **2026 rules:** no new UK scrapping rule was found for 2026. EU Regulation 2026/1738 applies in the EU only.
- **Cash:** the site makes no statement about cash, following the owner's rule.

## 9. Completed implementation (published 11 Dec 2026)

| # | Change | File | Tested |
|---|---|---|---|
| 1 | Jump-start town headline and title now read "Car Jump Start in {Town}" | `src/components/TownService.tsx` | vitest (Egham title) |
| 2 | The "More in {town}" link uses the town's area anchor text | `src/components/TownService.tsx` | diff reviewed |
| 3 | Long descriptions move the phone CTA forward | `src/lib/seo.ts` | vitest, all 297 URLs |
| 4 | SORN FAQ | `src/lib/faqs.ts` | vitest suite |
| 5 | `ulez` flag on 13 London-borough towns | `src/lib/site.ts` | vitest (exactly 13 towns) |
| 6 | ULEZ FAQ on those area pages | `src/routes/areas.$slug.tsx` | vitest (Kingston yes; Woking and Guildford no) |
| 7 | "Spares or repairs" FAQ | `src/lib/landings.ts` | vitest suite |
| 8 | robots.txt disallows `/_serverFn/` and `/api/` | `public/robots.txt` | diff reviewed |

A cash FAQ was added and then **fully reverted**, because it broke the owner's rule "Never say cash is illegal". The rule is restored in the project memory, and the final diff contains no cash wording.

No new pages were created, and no URLs, designs or campaigns were changed.

## 10. Monitoring infrastructure

The files are `monitoring/`, `.github/workflows/seo-monitor.yml`, `seo-automation-register.csv` and `seo-alert-configuration.csv`.

**What it does:**

- **Daily technical check:** covers all sitemap URLs, the apex redirect, robots, llms.txt, the sitemap, status, noindex, canonical, title, H1, description, JSON-LD and tel links. It also flags duplicate titles and changes to the sitemap.
- **Weekly competitor snapshot:** records each page's title, description, H1, H2, word count, prices shown and a content hash, and diffs them against the previous run.
- **Outputs:** history is committed to `monitoring/history/`. Critical and warning alerts go to one labelled GitHub issue, which is commented on rather than duplicated.
- **Safety:** retries with backoff, a 30-second timeout, a concurrency lock, and no paid services.
- **Credentials:** only `GITHUB_TOKEN`.

**Controls:**

- **Pause:** set `"enabled": false` in `monitoring/config.json`, or disable the workflow.
- **Recovery:** rerun it with `workflow_dispatch`.

**Tested:** both modes were run manually on 11 December 2026.

- Technical: 297 URLs, 0 non-200, and 1 critical alert (the apex parking page).
- Competitor: 9 of 9 pages fetched.

**Not yet tested:**

- Scheduled runs and issue creation. GitHub runs schedules only from the default branch, so **the monitor is not active until it is merged.**
- GSC and Semrush are not pulled automatically, because that needs credentials or paid API access the owner has not approved.

## 11. Outstanding approvals, manual setup and blockers

The full list is in `owner-approval-register.csv`.

1. Fix the apex domain forwarding. **Critical.**
2. Request indexing, working through `manual-indexing-plan.md`. The draft is now published.
3. Supply a GA4 measurement ID.
4. Give GBP access.
5. Merge the monitoring workflow to `main`.
6. Confirm EVs and hybrids, salvage and breakers wording, the new towns, the Certificate of Destruction wording, and the licence number.
7. Optional: store GSC credentials, and try "Scrap My Car {Town}" titles on area pages.

## 12. Future priorities

These are in `90-day-growth-roadmap.md`:

- Days 1–30: foundations.
- Days 31–60: improve the pages that rank, and get genuine reviews.
- Days 61–90: measure against the baseline and plan the next quarter.

## Export file index

There are 41 files, all in `seo-intelligence/exports/`:

- `website-inventory.csv`, `seo-performance-baseline.csv`, `google-search-console-opportunities.csv`
- `keyword-discovery-register.csv`, `emerging-keyword-register.csv`, `keyword-ranking-register.csv`, `keyword-to-url-mapping.csv`, `content-decay-register.csv`
- `competitor-register.csv`, `competitor-change-monitoring.csv`, `competitor-keyword-gap-analysis.csv`, `competitor-service-gap-analysis.csv`, `competitor-location-gap-analysis.csv`, `competitor-pricing-register.csv`
- `geographic-opportunity-matrix.csv`, `service-location-matrix.csv`, `local-seo-opportunities.csv`, `google-business-profile-audit.csv`, `ai-search-visibility-register.csv`, `business-entity-audit.csv`
- `technical-seo-audit.csv`, `indexing-audit.csv`, `core-web-vitals-register.csv`, `internal-linking-opportunities.csv`, `backlink-opportunities.csv`
- `conversion-opportunities.csv`, `lead-quality-register.csv`, `seasonal-opportunity-calendar.csv`, `content-refresh-register.csv`, `seo-metadata-register.csv`
- `seo-opportunity-priority-matrix.csv`, `seo-automation-register.csv`, `seo-alert-configuration.csv`, `seo-implementation-backlog.csv`, `owner-approval-register.csv`, `seo-quality-assurance-report.csv`
- `complete-indexable-urls.txt` (297 verified URLs), `newly-created-pages.txt` (none created), `priority-indexing-urls.txt` (18 URLs), plus `changed-urls-2026-12-11.csv` and `manual-indexing-plan.md`
- `90-day-growth-roadmap.md` and this report

**Data notes:**

- The GSC exports are the top 100 queries out of 159, and the top 50 pages out of 146.
- Semrush volumes are third-party estimates.
- Backlink data was not available: Semrush returned none, and no backlink tool was used.
