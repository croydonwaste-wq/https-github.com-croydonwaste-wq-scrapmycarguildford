#!/usr/bin/env python3
"""Compares the pre-publish crawl with the post-publish crawl (both 11 Dec 2026)
and writes the manual-indexing lists to seo-intelligence/exports/.

Run:  python3 -I seo-intelligence/scripts/build_indexing_lists.py
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
pre = {d["url"]: d for d in json.load(open(ROOT / "data/crawl-2026-12-11.json"))}
post = {d["url"]: d for d in json.load(open(ROOT / "data/crawl-2026-12-11-post-publish.json"))}
assert set(pre) == set(post) and all(d["status"] == 200 for d in post.values())
path = lambda u: "/" + u.split(".co.uk/", 1)[1]
ULEZ = {"brentford", "chessington", "feltham", "hampton", "hounslow", "isleworth", "kingston",
        "new-malden", "richmond", "surbiton", "teddington", "twickenham", "worcester-park"}
GSC_NEAR = {"/jump-start/egham", "/jump-start/guildford", "/jump-start/camberley"}
HUBS = {"/", "/areas", "/faq", "/scrap-car-collection", "/vehicle-recovery", "/jump-start", "/sell-damaged-car",
        "/sell-non-runner-car", "/scrap-van-collection", "/scrap-motorbike", "/scrap-quad-bike", "/mobile-mechanic-guildford", "/contact"}

rows = []
for u in sorted(post, key=lambda x: path(x)):
    a, b, p = pre[u], post[u], path(u)
    what = []
    if a["title"] != b["title"]:
        what.append(f"title now '{b['title'][0]}'")
    if p.startswith("/areas/") and p.split("/")[2] in ULEZ:
        what.append("ULEZ FAQ added (+schema)")
    if p == "/faq":
        what.append("SORN FAQ added")
    if p == "/sell-non-runner-car":
        what.append("spares-or-repairs FAQ added")
    if p.count("/") == 2 and p.split("/")[1] in ("vehicle-recovery", "jump-start", "scrap-caravan", "scrap-motorbike", "scrap-quad-bike"):
        what.append("'More in town' link text")
    if a["desc"] != b["desc"]:
        what.append("meta description (phone moved forward)")
    if not what:
        continue
    if "FAQ" in " ".join(what) or p in GSC_NEAR:
        tier = 1
    elif a["title"] != b["title"] or p in HUBS:
        tier = 2
    else:
        tier = 3
    rows.append([u, tier, "; ".join(what), a["words"], b["words"]])
rows.sort(key=lambda r: (r[1], path(r[0])))

OUT = ROOT / "exports"
with open(OUT / "changed-urls-2026-12-11.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["url", "indexing_tier", "what_changed", "words_before", "words_after"])
    w.writerows(rows)
(OUT / "complete-indexable-urls.txt").write_text("\n".join(sorted(post, key=path)) + "\n")
t1 = [r[0] for r in rows if r[1] == 1]
t2 = [r[0] for r in rows if r[1] == 2]
t3 = [r[0] for r in rows if r[1] == 3]
(OUT / "priority-indexing-urls.txt").write_text(
    "# Pages with new content, plus the jump-start pages already near page one (published 11 Dec 2026).\n"
    "# GSC > URL Inspection > paste URL > Request indexing. Google allows roughly 10 requests a day.\n"
    + "\n".join(t1) + "\n")
(OUT / "manual-indexing-plan.md").write_text(f"""# Manual indexing plan (changes published 11 Dec 2026)

Verified by recrawling all 297 live URLs after publishing and comparing them with the morning crawl.
All 297 return 200. {len(rows)} pages changed; 5 did not.

Request indexing in Google Search Console, under URL Inspection: paste a URL, then Request indexing.
Google limits manual requests to roughly 10 a day per property. Anything you don't request is still picked up
through the sitemap, which Google already reads. Resubmit `sitemap.xml` once under Sitemaps to prompt it.

| Tier | Pages | What changed | Suggested days |
|---|---|---|---|
| 1 | {len(t1)} | New FAQ content (13 ULEZ towns, /faq, /sell-non-runner-car) and the 3 jump-start pages at positions 9–11 | Days 1–2 |
| 2 | {len(t2)} | Jump-start title changes and main hub pages (description reordered) | Days 3–8 |
| 3 | {len(t3)} | Description reordered or one link's wording changed only | Leave to the sitemap |

Full list with reasons: `changed-urls-2026-12-11.csv`. All URLs: `complete-indexable-urls.txt`.

## Tier 1
""" + "\n".join(t1) + "\n\n## Tier 2\n" + "\n".join(t2) + "\n\n## Tier 3 (sitemap)\n" + "\n".join(t3) + "\n")
print(len(rows), len(t1), len(t2), len(t3))
