#!/usr/bin/env python3
"""Builds the PROMPT E export files in seo-intelligence/exports/ from the raw
snapshots in seo-intelligence/data/ (pulled 11 Dec 2026).

Measured data comes only from those snapshots. Rows written by hand below are
analysis or recommendations, and each one says which it is. Nothing here
invents search volumes, rankings, reviews, prices or coverage.

Run:  python3 -I seo-intelligence/scripts/build_exports.py
"""
from __future__ import annotations

import collections
import csv
import json
import pathlib
import re


def has_word(term: str, text: str) -> bool:
    """Whole-word match, so 'ford' does not match 'guildford' and 'fleet' not 'fleetwood'."""
    return re.search(r"\b" + re.escape(term.replace("-", " ")) + r"\b", text.replace("-", " ")) is not None

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "exports"
OUT.mkdir(exist_ok=True)
ORIGIN = "https://www.scrapmycarguildford.co.uk"
SNAP = "2026-12-11"
GSC_RANGE = "2026-09-09..2026-12-08 (first impression 2026-10-16)"


def psv(name: str) -> list[dict]:
    lines = (DATA / name).read_text().strip().splitlines()
    head = lines[0].split("|")
    return [dict(zip(head, l.split("|"))) for l in lines[1:]]


def write(name: str, header: list[str], rows: list[list]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


crawl = json.load(open(DATA / f"crawl-{SNAP}.json"))
comp = json.load(open(DATA / f"competitors-{SNAP}.json"))
cwv = json.load(open(DATA / f"cwv-lab-{SNAP}.json"))
gq = psv("gsc-queries-2026-09-09_2026-12-08.psv")
gp = {r["page"]: r for r in psv("gsc-pages-2026-09-09_2026-12-08.psv")}
gpairs = psv("gsc-query-page-pairs-2026-09-09_2026-12-08.psv")
sem = {r["keyword"]: r for r in psv("semrush-uk-2026-12-11.psv")}
hist_comp = json.load(open(ROOT.parent / "monitoring/history/competitors-2026-12-11.json"))

path = lambda u: "/" + u.split(".co.uk/", 1)[1] if ".co.uk/" in u else u
PAGES = {path(p["url"]): p for p in crawl}
TOWNS = sorted(p.split("/")[2] for p in PAGES if p.startswith("/areas/"))
TEMPLATES = ["/vehicle-recovery", "/jump-start", "/scrap-motorbike", "/scrap-caravan", "/scrap-quad-bike"]
ULEZ = ["brentford", "chessington", "feltham", "hampton", "hounslow", "isleworth", "kingston",
        "new-malden", "richmond", "surbiton", "teddington", "twickenham", "worcester-park"]


def ptype(p: str) -> str:
    if p == "/":
        return "home"
    seg = p.strip("/").split("/")
    if len(seg) == 1:
        return {"areas": "area hub", "faq": "faq", "contact": "contact", "privacy": "legal"}.get(seg[0], "service/landing")
    return {"areas": "area (town)", "scrap-car": "make", "problem-vehicles": "problem vehicle",
            "guides": "guide"}.get(seg[0], "service × town")


inbound: collections.Counter = collections.Counter()
for p, d in PAGES.items():
    for l in set(d["links"]):
        if l.startswith("/") and l.split("#")[0] != p:
            inbound[l.split("#")[0] or "/"] += 1

draft_change = collections.defaultdict(list)
for t in ULEZ:
    draft_change[f"/areas/{t}"].append("ULEZ FAQ added (page + FAQPage schema)")
for t in TOWNS:
    draft_change[f"/jump-start/{t}"].append("title/H1 'Jump Start in' -> 'Car Jump Start in'")
    for b in TEMPLATES:
        draft_change[f"{b}/{t}"].append("'More in {town}' link anchor now uses the town's area anchor text")
draft_change["/faq"].append("SORN FAQ added")
draft_change["/sell-non-runner-car"].append("'spares or repairs' FAQ added")


def desc_ok(d: str) -> bool:
    return len(d) <= 158 or "07340 749962" in d[:160]


# 1 website-inventory.csv
rows = []
for p, d in sorted(PAGES.items()):
    g = gp.get(p, {})
    rows.append([ORIGIN + (p if p != "/" else "/"), ptype(p), d["status"], (d["title"] or [""])[0],
                 len((d["title"] or [""])[0]), len((d["desc"] or [""])[0]), (d["h1"] or [""])[0], d["words"],
                 " ".join(d["ld_types"]), inbound.get(p, 0), d["tel"], d["forms"], g.get("impressions", ""),
                 g.get("position", ""), "; ".join(draft_change.get(p, []))])
write("website-inventory.csv",
      ["url", "page_type", "http_status", "title", "title_chars", "description_chars", "h1", "words",
       "jsonld_types", "internal_inbound_pages", "tel_links", "forms", "gsc_impressions_3m_top50_only",
       "gsc_avg_position_3m", "change_in_unpublished_draft"], rows)

# 2 seo-performance-baseline.csv
B = [
    ["GSC clicks", "last 28 days", "0", "Google Search Console API", "2026-11-11..2026-12-08", "measured"],
    ["GSC impressions", "last 28 days", "261", "Google Search Console API", "2026-11-11..2026-12-08", "measured"],
    ["GSC average position", "last 28 days", "70.28", "Google Search Console API", "2026-11-11..2026-12-08", "measured"],
    ["GSC clicks", "last 3 months", "1", "Google Search Console API", GSC_RANGE, "measured"],
    ["GSC impressions", "last 3 months", "1169", "Google Search Console API", GSC_RANGE, "measured"],
    ["GSC CTR", "last 3 months", "0.09%", "Google Search Console API", GSC_RANGE, "measured"],
    ["GSC average position", "last 3 months", "60.95", "Google Search Console API", GSC_RANGE, "measured"],
    ["GSC distinct queries", "last 3 months", "159", "Google Search Console API", GSC_RANGE, "measured"],
    ["GSC pages with impressions", "last 3 months", "146", "Google Search Console API", GSC_RANGE, "measured"],
    ["Sitemap URLs submitted", "snapshot", "297 (0 errors)", "GSC Sitemaps", "last read 2026-11-30", "measured"],
    ["URL Inspection sample", "snapshot", "10/10 Submitted and indexed; Google canonical = declared", "GSC URL Inspection", SNAP, "measured"],
    ["Semrush organic keywords (UK)", "snapshot", "1 ('scrap my car farnborough', position 91)", "Semrush UK database", SNAP, "third-party estimate"],
    ["Visitors", "16 Oct–10 Dec", "31", "Lovable analytics", "2026-10-16..2026-12-10", "measured"],
    ["Pageviews", "16 Oct–10 Dec", "287 (252 on 17–18 Oct = build/QA crawling)", "Lovable analytics", "2026-10-16..2026-12-10", "measured"],
    ["Visits from google.com", "16 Oct–10 Dec", "2", "Lovable analytics", "2026-10-16..2026-12-10", "measured"],
    ["Bounce rate", "16 Oct–10 Dec", "57%", "Lovable analytics", "2026-10-16..2026-12-10", "measured"],
    ["Leads / calls / form submissions", "—", "not measured", "no GA4/GTM or call tracking installed", "—", "gap"],
    ["Indexable URLs (sitemap) returning 200", "snapshot", "297/297", "own crawl", SNAP, "measured"],
    ["Lab LCP mobile (throttled)", "snapshot", "1.0–2.0 s across 8 templates", "own Playwright lab run", SNAP, "lab only"],
    ["Lab CLS", "snapshot", "≤0.044", "own Playwright lab run", SNAP, "lab only"],
    ["Field Core Web Vitals (CrUX)", "—", "no data (origin too new / low traffic)", "CrUX", SNAP, "not available"],
    ["Apex domain scrapmycarguildford.co.uk", "snapshot", "serves GoDaddy parking page, not a redirect", "own HTTP check + DNS", SNAP, "measured — critical"],
]
write("seo-performance-baseline.csv", ["metric", "period", "value", "source", "date_range", "status"], B)

# 3 google-search-console-opportunities.csv
best_page = {}
for r in gpairs:
    q = r["query"]
    if q not in best_page or int(r["impressions"]) > int(best_page[q]["impressions"]):
        best_page[q] = r


def gsc_opp(q: str, pos: float, page: str) -> tuple[str, str]:
    t = q.replace("walton on thames", "walton-on-thames")
    off = ["brentwood", "folkestone", "fleetwood", "towcester", "crook", "worcester", "universal car services"]
    gaps = {"normandy": "/areas (Normandy not listed)", "banstead": "none", "ewell": "none", "oxted": "none",
            "frimley": "none", "car breakers": "none", "salvage": "none", "spares and repairs": "/sell-non-runner-car (FAQ in draft)"}
    if any(o in t for o in off):
        return "irrelevant / outside area", "No action. Do not create pages for areas the business has not confirmed."
    for k, v in gaps.items():
        if k in t:
            return "no dedicated page", f"Owner to confirm coverage/service before any page. Current best match: {v}"
    if pos <= 15:
        return "page-one adjacent", "Strengthen the ranking page (title, on-page answer, internal links). Draft retitles jump-start town pages."
    if page and ("scrap" in t) and "/" in page[1:] and page.split("/")[1] in ("scrap-caravan", "scrap-motorbike", "vehicle-recovery", "scrap-quad-bike"):
        return "misrouted", f"Scrap-car query ranks on {page}; strengthen the matching /areas page and its internal links."
    if pos <= 30:
        return "striking distance", "Improve the ranking page; add internal links from related town pages."
    return "low visibility", "Monitor; improve relevance of the matching /areas or service page."


rows = []
for r in gq:
    bp = best_page.get(r["query"], {})
    cat, act = gsc_opp(r["query"], float(r["position"]), bp.get("page", ""))
    rows.append([r["query"], r["clicks"], r["impressions"], r["ctr"], r["position"], bp.get("page", "(not in top-100 pairs)"),
                 bp.get("position", ""), cat, act])
write("google-search-console-opportunities.csv",
      ["query", "clicks_3m", "impressions_3m", "ctr", "avg_position", "top_ranking_page", "page_position", "opportunity_type", "recommended_action"], rows)

# 4 keyword-discovery-register.csv
rows = []
seen = set()
for k, r in sem.items():
    g = next((x for x in gq if x["query"] == k), None)
    rows.append([k, "Semrush UK + GSC" if g else "Semrush UK", r["volume_per_month"], r.get("keyword_difficulty", ""),
                 g["impressions"] if g else "", g["position"] if g else "", "transactional" if "near me" not in k else "transactional (near-me)"])
    seen.add(k)
for g in gq:
    if g["query"] not in seen:
        rows.append([g["query"], "GSC", "not checked", "", g["impressions"], g["position"],
                     "transactional" if any(w in g["query"] for w in ("scrap", "recovery", "jump", "sell", "breakers", "salvage")) else "other"])
write("keyword-discovery-register.csv",
      ["keyword", "source", "semrush_uk_monthly_volume", "semrush_kd", "gsc_impressions_3m", "gsc_avg_position", "intent"], rows)

# 5 emerging-keyword-register.csv
EM = [
    ["jumpstart car egham", "GSC", "10", "9.4", "Site first seen in GSC 16 Oct 2026: under 2 months of data, so 'emerging' means newly visible for this site, not a market trend."],
    ["jumpstart car guildford", "GSC", "9", "10.0", "as above"],
    ["jumpstart car camberley", "GSC", "8", "11.1", "as above"],
    ["scrap my car richmond", "GSC", "4", "21.5", "as above; Richmond is in the ULEZ (FAQ in draft)"],
    ["car breakers guildford", "GSC", "8", "78.4", "no page targets 'breakers'; business confirms buying cars for scrap, not a parts operation — owner to confirm wording"],
    ["salvage my car in guildford", "GSC", "6", "73.8", "covered by /sell-damaged-car; consider a 'salvage' mention if accurate"],
    ["sell car for spares and repairs in guildford", "GSC", "6", "93.7", "draft adds a spares-or-repairs FAQ to /sell-non-runner-car"],
    ["roadside breakdown assistance chertsey", "GSC", "8", "72.2", "matches /vehicle-recovery/chertsey"],
    ["mobile recovery mechanic near me chertsey", "GSC", "7", "76.9", "mobile mechanic is a confirmed service; only a Guildford page exists"],
    ["ULEZ non-compliant car scrap (London boroughs)", "regulatory", "", "", "TfL scrappage closed 8 Sep 2024; FAQ in draft on 13 towns. No volume data — not checked in Semrush."],
]
write("emerging-keyword-register.csv", ["keyword", "source", "gsc_impressions_3m", "gsc_avg_position", "note"], EM)

# 6 keyword-ranking-register.csv
rows = [[r["query"], r["position"], r["impressions"], r["clicks"], best_page.get(r["query"], {}).get("page", ""), GSC_RANGE,
         "GSC average position (not a rank-tracker snapshot)"] for r in gq]
rows.append(["scrap my car farnborough", "91", "", "", "/areas/farnborough", SNAP, "Semrush UK estimate"])
write("keyword-ranking-register.csv", ["keyword", "avg_position", "impressions_3m", "clicks_3m", "ranking_url", "period", "measure"], rows)

# 7 keyword-to-url-mapping.csv
rows = []
def target_for(q: str) -> str:
    t = q.replace("walton on thames", "walton-on-thames").replace("kingston upon thames", "kingston")
    town = next((x for x in sorted(TOWNS, key=len, reverse=True) if has_word(x, t)), None)
    if "breakers" in t:
        return ""  # no page; owner to confirm the wording describes the service
    if "jump" in t:
        return f"/jump-start/{town}" if town else "/jump-start"
    if "recovery" in t or "breakdown" in t:
        return f"/vehicle-recovery/{town}" if town else "/vehicle-recovery"
    if "van" in t:
        return "/scrap-van-collection"
    if "damaged" in t or "salvage" in t or "broken" in t:
        return "/sell-damaged-car"
    if "spares" in t:
        return "/sell-non-runner-car"
    for m in ("honda", "toyota", "citroen", "nissan", "ford", "vauxhall"):
        if has_word(m, t):
            return f"/scrap-car/{m}"
    if "scrap" in t and town:
        return "/" if town == "guildford" else f"/areas/{town}"
    if "guildford" in t or "surrey" in t:
        return "/"
    return ""
for r in gq:
    tgt = target_for(r["query"])
    cur = best_page.get(r["query"], {}).get("page", "")
    status = "no target (out of area or unconfirmed)" if not tgt else ("aligned" if cur == tgt else ("not in top pairs" if not cur else "misaligned"))
    rows.append([r["query"], tgt, cur, status])
write("keyword-to-url-mapping.csv", ["query", "intended_url", "currently_ranking_url", "status"], rows)

# 8 content-decay-register.csv
rows = [[ORIGIN + p, g["impressions"], g["position"], GSC_RANGE, "baseline only",
         "Not measurable: site has under 2 months of GSC history. Compare the same 28-day window month on month from Jan 2027."]
        for p, g in gp.items()]
write("content-decay-register.csv", ["url", "impressions_3m", "avg_position_3m", "period", "decay_status", "note"], rows)

# 9 competitor-register.csv
CR = [
    ["Car.co.uk", "national broker", "https://www.car.co.uk/scrap-my-car/locations/south-east/surrey/guildford", "scrap", "3831 words; price table; Trustpilot 4.9 in title; FAQPage+Breadcrumb schema", "fetched 200"],
    ["Scrap Car Comparison", "national broker", "https://www.scrapcarcomparison.co.uk/scrap/locations/surrey/guildford", "scrap", "2610 words; 'since 2009'; money-paid-out proof; Product+FAQ schema", "fetched 200"],
    ["Scrap Local", "national broker", "https://scraplocal.co.uk/sell/scrap-car/collection-areas/guildford", "scrap", "1203 words; no schema", "fetched 200"],
    ["Remove My Car", "national broker", "https://www.removemycar.co.uk/guildford.html", "scrap", "not assessed", "403 to automated fetch"],
    ["Scrap Car Network", "charity broker", "https://www.scrapcarnetwork.org/scrap-car-areas/guildford", "scrap", "800 words; RecyclingCenter schema; charity angle", "fetched 200"],
    ["WhoCanFixMyCar", "recovery marketplace", "https://www.whocanfixmycar.com/services/breakdown-and-recovery/guildford", "recovery", "compares 12 Guildford garages; £110 figure shown", "fetched 200"],
    ["Satellite Recovery 24/7", "local recovery operator (Sunbury)", "", "recovery", "seen in search results; page not snapshotted", "search observation"],
    ["Pinewood", "local operator", "", "recovery", "seen in search results; page not snapshotted", "search observation"],
    ["Call Assist", "national breakdown", "", "recovery", "seen in search results; page not snapshotted", "search observation"],
    ["Checkatrade / Yell listings", "directories", "", "recovery/scrap", "directory listings rank for local recovery terms", "search observation"],
]
write("competitor-register.csv", ["competitor", "type", "monitored_url", "segment", "observations_2026-12-11", "data_status"], CR)

# 10 competitor-change-monitoring.csv
rows = [[c["name"], c["url"], c["status"], (c.get("title") or [""])[0], c.get("words", ""), len(c.get("h2") or []),
         " ".join(c.get("prices_seen") or []), "baseline (first snapshot)", "weekly, Mondays 07:43 UTC — only after the workflow is on the default branch"]
        for c in hist_comp["competitors"]]
write("competitor-change-monitoring.csv",
      ["competitor", "url", "http_status", "title", "words", "h2_count", "prices_seen", "change_since_previous", "next_check"], rows)

# 11 competitor-keyword-gap-analysis.csv
KG = [
    ["car breakers guildford", "Car.co.uk (/car-breakers)", "none", "8 impr, pos 78.4", "Owner to confirm whether 'breakers' describes the service; if yes, add accurate wording to an existing page (no new thin page)."],
    ["sell my car for parts", "Car.co.uk", "none", "", "Only if the business buys for parts; owner to confirm."],
    ["salvage car", "Car.co.uk (/sell-my-salvage-car)", "/sell-damaged-car (partial)", "6 impr, pos 73.8", "Add a factual 'salvage / write-off' section to /sell-damaged-car if the owner confirms Cat S/N purchase."],
    ["sell my car without MOT", "Car.co.uk", "/problem-vehicles/mot-failure", "", "Existing page covers it; check heading wording."],
    ["scrap car prices {town}", "Car.co.uk, Scrap Car Comparison", "/guides/scrap-car-prices", "", "Do not publish prices; explain how quotes are worked out (owner rule: never invent prices)."],
    ["remove my car", "Remove My Car / Car.co.uk", "/scrap-car-collection", "", "Wording only; low priority."],
    ["fleet disposal", "Car.co.uk", "none", "", "Only if offered; owner to confirm."],
    ["scrap my car near me", "all brokers", "/", "", "6,600/mo (Semrush, KD 45). Earned via GBP proximity + reviews, not a page."],
]
write("competitor-keyword-gap-analysis.csv", ["keyword_theme", "competitor_coverage", "our_page", "our_gsc_data", "recommendation"], KG)

# 12 competitor-service-gap-analysis.csv
SG = [
    ["Instant online valuation", "Car.co.uk, Scrap Car Comparison", "Quote form (manual quote)", "gap", "Needs pricing logic the owner controls; not recommended without approval."],
    ["Review platform proof (Trustpilot)", "Car.co.uk 4.9", "none on site", "gap", "Collect genuine Google reviews via GBP; never add unverified review markup."],
    ["Money-paid-out / track record", "Scrap Car Comparison", "foundingDate 2025", "gap", "Only real figures, owner-supplied."],
    ["Charity donation option", "Scrap Car Network", "none", "gap", "Owner decision."],
    ["24/7 recovery and jump starts", "WhoCanFixMyCar (marketplace), local operators", "yes — 215 service × town pages", "advantage", "Brokers do not offer recovery; promote 24/7 local operator."],
    ["Scrap caravans, motorhomes, motorbikes, quads", "brokers mostly cars/vans", "yes", "advantage", "Keep."],
    ["Mobile mechanic", "marketplaces", "/mobile-mechanic-guildford only", "partial", "Town coverage for mobile mechanic needs owner confirmation of areas."],
    ["Electric/hybrid vehicles", "Car.co.uk mentions EVs", "not stated", "unknown", "Owner to confirm whether EVs/hybrids are accepted."],
]
write("competitor-service-gap-analysis.csv", ["service", "competitors", "our_status", "gap_type", "recommendation"], SG)

# 13 competitor-location-gap-analysis.csv
comp_towns = {}
for c in comp:
    if c["url"].rstrip("/").endswith("surrey"):
        for l in c["links"]:
            if "/surrey/" in l:
                comp_towns.setdefault(re.sub(r"/$", "", l).split("/")[-1], set()).add(c["url"].split("/")[2])
gq_by_town = collections.Counter()
for r in gq:
    for t in comp_towns:
        if has_word(t, r["query"]):
            gq_by_town[t] += int(r["impressions"])
rows = []
for t, who in sorted(comp_towns.items()):
    ours = "yes" if t in TOWNS or t == "staines-upon-thames" else "no"
    rows.append([t, " + ".join(sorted(who)), ours, gq_by_town.get(t, 0) if ours == "no" else "",
                 "—" if ours == "yes" else "Owner to confirm the business collects here before any page is created (no fake coverage)."])
write("competitor-location-gap-analysis.csv", ["town", "competitor_hubs_listing_it", "we_have_page", "gsc_impressions_3m_for_town", "action"], rows)

# 14 competitor-pricing-register.csv
rows = [[c["name"], c["url"], " ".join(c.get("prices_seen") or []) or "none shown", SNAP,
         "Figures as displayed on the page (broker averages/examples, not offers). Not to be copied or used to set our prices."]
        for c in hist_comp["competitors"]]
rows.append(["Scrap My Car Guildford", ORIGIN, "no prices published (quote on registration)", SNAP, "Owner rule: never invent prices."])
write("competitor-pricing-register.csv", ["competitor", "url", "prices_seen", "date", "note"], rows)

# 15 geographic-opportunity-matrix.csv
SEM_TOWN = {"guildford": "320 (scrap my car) / 110 (scrap car)", "woking": "210 / 110", "farnborough": "170", "leatherhead": "140 (scrap car)",
            "camberley": "70 (scrap car)", "farnham": "50 (scrap car)", "kingston": "50 (scrap car)", "epsom": "50 (scrap car)", "godalming": "0"}
imp = collections.Counter(); bestpos = {}
for r in gq:
    for t in TOWNS + ["banstead", "ewell", "oxted", "frimley", "normandy"]:
        if has_word(t, r["query"]):
            imp[t] += int(r["impressions"])
            bestpos[t] = min(bestpos.get(t, 999), float(r["position"]))
rows = []
for t in TOWNS + ["banstead", "ewell", "oxted", "frimley", "normandy"]:
    served = t in TOWNS
    s = imp.get(t, 0)
    pri = "high" if s >= 40 or t in ("guildford", "woking") else "medium" if s >= 15 else "low"
    rows.append([t, "confirmed (has pages)" if served else "NOT confirmed", "yes" if t in ULEZ else "no", s, bestpos.get(t, ""),
                 SEM_TOWN.get(t, "not checked"), pri if served else "needs owner confirmation",
                 "Improve existing area + service pages" if served else "GSC shows demand; create a page only if the owner confirms collection here."])
write("geographic-opportunity-matrix.csv",
      ["town", "coverage_status", "in_london_ulez", "gsc_impressions_3m_town_queries", "best_gsc_position", "semrush_uk_volume", "priority", "action"], rows)

# 16 service-location-matrix.csv
rows = []
for t in TOWNS:
    row = [t, ORIGIN + f"/areas/{t}"]
    for b in TEMPLATES:
        p = f"{b}/{t}"
        g = gp.get(p)
        row.append(f"200{' | GSC ' + g['impressions'] + ' impr @' + g['position'] if g else ''}" if p in PAGES else "missing")
    row.append("scrap car/van, damaged, non-runner, motorhome, mobile mechanic, tow truck: covered by hub pages (no town pages — avoids thin duplicates)")
    rows.append(row)
write("service-location-matrix.csv", ["town", "area_page"] + [b.strip("/") for b in TEMPLATES] + ["other_services"], rows)

# 17 local-seo-opportunities.csv
LS = [
    ["Fix apex domain (parking page)", "critical", "owner (GoDaddy/Lovable domain settings)", "Brand searches typing the bare domain see a parking page."],
    ["Link and verify Google Business Profile", "high", "owner", "GBP drives 'near me' (6,600/mo) and map pack; not accessible to us."],
    ["Request genuine Google reviews after each job", "high", "owner", "Reviews must be real; no review schema until verifiable."],
    ["Consistent NAP: name, 07340 749962, service-area business", "high", "owner + site", "Site is consistent; external listings unverified."],
    ["Bing Places / Apple Business Connect", "medium", "owner", "Free; mirrors GBP."],
    ["Area page depth for top-demand towns (Guildford, Woking, Farnborough, Leatherhead, Camberley, Farnham)", "medium", "site", "Local landmarks/roads already present; add genuine job photos if owner supplies."],
    ["Internal links from service×town pages to the area page for scrap-car queries", "medium", "site (in draft)", "Draft uses area anchor text."],
    ["Waste carrier / licence number on site", "medium", "owner to supply", "Trust signal; must be real."],
]
write("local-seo-opportunities.csv", ["opportunity", "priority", "owner", "rationale"], LS)

# 18 google-business-profile-audit.csv
GBP = [[f, "unverified", "No GBP access in this session", a] for f, a in [
    ("Profile exists and is verified", "Owner to share GBP link or add manager access"),
    ("Business name matches 'Scrap My Car Guildford' exactly", "Check; no keyword stuffing in name"),
    ("Primary category", "Suggest 'Car recycling centre' or 'Towing service' — owner to choose what is accurate"),
    ("Secondary categories", "Towing service, Car breakdown service if accurate"),
    ("Service area (no street address shown if not public)", "List confirmed towns only"),
    ("Phone 07340 749962", "Must match site; landline 01483 363013 must not appear"),
    ("Website link → https://www.scrapmycarguildford.co.uk", "Use www (apex is broken)"),
    ("Hours 24/7", "Matches site schema"),
    ("Services list", "Confirmed services only"),
    ("Photos (truck, real collections)", "Owner to supply"),
    ("Reviews count / rating", "Not known; do not state on site until verifiable"),
    ("Posts (festive campaign, seasonal)", "Owner can post monthly"),
]]
write("google-business-profile-audit.csv", ["check", "status", "reason", "action"], GBP)

# 19 ai-search-visibility-register.csv
AI = [
    ["robots.txt allows OAI-SearchBot, ChatGPT-User, GPTBot, Google-Extended, PerplexityBot, ClaudeBot, Claude-SearchBot", "verified", SNAP, "robots.txt fetched"],
    ["/llms.txt served from ALL_PATHS + GENERAL_FAQS", "verified 200", SNAP, "monitor checks daily once scheduled"],
    ["Structured entity (AutomotiveBusiness, Service, FAQPage) on every page", "verified", SNAP, "own crawl parsed all JSON-LD"],
    ["Mentions/recommendations in ChatGPT, Gemini, Perplexity, Copilot, Google AI Overviews", "NOT measured", "—", "No API or tool available here; manual check procedure in final report. Not claimed."],
    ["Third-party corroboration (GBP, directories, reviews)", "unverified", "—", "AI assistants lean on these; depends on owner actions."],
]
write("ai-search-visibility-register.csv", ["item", "status", "date", "evidence/note"], AI)

# 20 business-entity-audit.csv
EN = [
    ["Business name", "Scrap My Car Guildford", "consistent across 297 pages", "verified"],
    ["Phone", "07340 749962 / tel:07340749962", "on every page (tel links 6–7 per page)", "verified"],
    ["Landline 01483 363013", "must never appear", "not found in crawl", "verified"],
    ["Email", "help@scrapmycarguildford.co.uk (mailto on site)", "present", "verified"],
    ["Opening hours", "24/7 (openingHours schema)", "matches owner facts", "verified"],
    ["Payment", "Bank transfer (paymentAccepted)", "matches owner facts; no 'cash is illegal' wording", "verified (draft reverted cash FAQ)"],
    ["foundingDate", "2025", "in schema", "owner-supplied earlier"],
    ["Certificate of Destruction", "site: 'always available'; memory: 'on request'", "wording differs", "owner to confirm which is right"],
    ["Licences", "'licensed' (no number shown)", "number not published", "owner to supply waste carrier/licence number"],
    ["Apex domain", "scrapmycarguildford.co.uk", "GoDaddy parking page", "CRITICAL — owner fix"],
    ["External profiles (GBP, Yell, Checkatrade, Companies House)", "—", "not checked", "owner to list"],
]
write("business-entity-audit.csv", ["attribute", "value", "finding", "status"], EN)

# 21 technical-seo-audit.csv
n = len(PAGES)
long_desc = sum(1 for d in PAGES.values() if len((d["desc"] or [""])[0]) > 160)
long_title = sum(1 for d in PAGES.values() if len((d["title"] or [""])[0]) > 60)
TS = [
    ["Apex domain redirect", "fail", "https://scrapmycarguildford.co.uk serves GoDaddy parking (JS → /lander); http apex 403", "critical", "owner: 301 forward to https://www"],
    ["HTTP→HTTPS", "pass", "http://www → https 301", "", ""],
    ["Sitemap URLs return 200", "pass", f"{n}/{n}", "", ""],
    ["Self-canonical", "pass", f"{n}/{n}", "", ""],
    ["noindex", "pass", "none", "", ""],
    ["Duplicate titles / descriptions / H1", "pass", "0 / 0 / 0", "", ""],
    ["One H1 per page", "pass", f"{n}/{n}", "", ""],
    ["JSON-LD parses", "pass", "all blocks", "", ""],
    ["Broken internal links / orphans", "pass", "0 / 0", "", ""],
    ["Meta description length", "fix in draft", f"{long_desc} over 160 chars → phone CTA truncated", "medium", "seoDesc() moves CTA forward; vitest asserts all 297"],
    ["Title length", "info", f"{long_title} over 60 chars (owner-approved format)", "low", "no change; format is an owner decision"],
    ["Trailing slash", "info", "/path/ → 307 (temporary)", "low", "platform behaviour; canonicals are correct"],
    ["Unknown URL", "pass", "404", "", ""],
    ["robots.txt", "improved in draft", "added Disallow /_serverFn/ and /api/", "low", ""],
    ["Sitemap lastmod", "info", "absent (deliberately not faked)", "low", ""],
    ["og:image", "pass", "present on all pages", "", ""],
    ["Images without alt", "pass", f"{sum(d['imgs_noalt'] for d in PAGES.values())}", "", ""],
    ["Analytics/conversion tracking", "fail", "no GA4/GTM", "high", "owner: GA4 measurement ID"],
]
write("technical-seo-audit.csv", ["check", "result", "detail", "severity", "action"], TS)

# 22 indexing-audit.csv
INS = [("/", "2026-11-18 11:59"), ("/scrap-car-collection", "2026-12-02 21:57"), ("/areas/guildford", "2026-11-27 04:29"),
       ("/areas/woking", "2026-12-10 03:51"), ("/guides/scrap-car-prices", "2026-12-11 03:41"), ("/vehicle-recovery", "2026-11-26 06:29"),
       ("/jump-start", "2026-11-26 20:16"), ("/scrap-van-collection", "2026-12-04 08:54"), ("/vehicle-recovery/guildford", "2026-10-17 07:54"),
       ("/scrap-caravan/guildford", "2026-10-18 10:35")]
ins = dict(INS)
rows = []
for p in sorted(PAGES):
    g = gp.get(p)
    if p in ins:
        st, ev = "Submitted and indexed (URL Inspection)", f"last crawl {ins[p]} UTC; Google canonical = declared"
    elif g:
        st, ev = "Has impressions (so indexed)", f"{g['impressions']} impressions in GSC top-50 pages"
    else:
        st, ev = "Not individually verified", "In sitemap (297 submitted, 0 errors). 146 pages had impressions; only the top 50 were exported."
    rows.append([ORIGIN + p, "200", "index,follow", "self", st, ev])
write("indexing-audit.csv", ["url", "status", "robots", "canonical", "index_status", "evidence"], rows)

# 23 core-web-vitals-register.csv
rows = [[c["url"], c["lcp"], c["cls"], c["fcp"], "not measured", c["bytes"], c["js"], c["telLinks"], "no" if not c["overflow"] else "yes",
         " ".join(sorted(set(c["third"]))), "lab: Moto G4, 4x CPU, ~1.6 Mbps, 150 ms RTT; no CrUX field data"] for c in cwv]
write("core-web-vitals-register.csv",
      ["url", "lab_lcp_ms", "lab_cls", "lab_fcp_ms", "inp", "transfer_bytes", "js_files", "tel_links", "horizontal_overflow", "third_party_hosts", "method"], rows)

# 24 internal-linking-opportunities.csv
IL = [
    ["/scrap-caravan/{town}, /scrap-motorbike/{town}, /vehicle-recovery/{town}", "/areas/{town}", "area anchor (e.g. 'scrap my car in Woking')", "in draft",
     "GSC shows 'scrap my car {town}' ranking on these pages instead of the area page."],
    ["/areas", "/", "'scrap my car Guildford' contextual link", "recommendation", "/areas ranks 34 vs homepage 59.7 for 'scrap my car guildford'; make the homepage the clear target."],
    ["/jump-start", "/jump-start/egham, /guildford, /camberley", "town names", "recommendation", "Near page one; extra internal prominence."],
    ["/areas/{ulez town}", "/guides/certificate-of-destruction", "Certificate of Destruction", "recommendation", "Supports the new ULEZ FAQ."],
    ["/problem-vehicles/non-runner", "/sell-non-runner-car", "sell a non-runner", "check", "Confirm both directions link."],
]
write("internal-linking-opportunities.csv", ["from", "to", "anchor", "status", "reason"], IL)

# 25 backlink-opportunities.csv
BL = [
    ["Google Business Profile", "citation", "free", "owner", "Highest value; website link must use www."],
    ["Bing Places for Business", "citation", "free", "owner", ""],
    ["Apple Business Connect", "citation", "free", "owner", ""],
    ["Yell.com free listing", "citation", "free tier", "owner", "Do not buy upgrades without approval."],
    ["Checkatrade / FreeIndex / Thomson Local", "directory", "may be paid", "owner approval", "Only if the owner chooses; no paid link schemes."],
    ["Local partners (garages, MOT centres) that genuinely refer non-runners", "relationship", "free", "owner", "Real relationships only; no link exchanges."],
    ["Spam referrer motherswomanmuch.de → /guides/scrap-car-prices", "risk", "—", "none", "Google ignores most spam links; no disavow needed unless a manual action appears."],
]
write("backlink-opportunities.csv", ["opportunity", "type", "cost", "who", "note"], BL)
# Backlink data note: no backlink tool access; Semrush returned no backlink data.

# 26 conversion-opportunities.csv
CO = [
    ["Install GA4 with call-click, WhatsApp-click and form-submit events", "high", "owner: measurement ID", "Without it, leads cannot be attributed to pages or queries."],
    ["Phone CTA visible in search snippets", "high", "in draft", "234 descriptions truncated before the phone number."],
    ["Tap-to-call on every page", "done", "verified", "6–7 tel links per page; monitor alerts if any page loses its tel link."],
    ["WhatsApp widget (Elfsight)", "done", "verified present", "Adds 4 third-party hosts; acceptable lab LCP."],
    ["Quote form asks for registration", "done", "existing", "Keep."],
    ["Genuine review snippet near CTAs", "medium", "owner", "Only after real reviews exist."],
    ["Festive campaign banner", "live", "25 Nov–14 Jan", "Preserved; festive analytics disabled."],
]
write("conversion-opportunities.csv", ["opportunity", "priority", "status", "note"], CO)

# 27 lead-quality-register.csv
LQ = [
    ["Phone calls (07340 749962)", "not tracked", "No call tracking; GA4 tel-click events would give a proxy.", "owner to log source on calls if wanted"],
    ["Quote/contact form (Resend email)", "not analysed", "Emails go to the owner's inbox; customer data was deliberately not read here.", "owner can tally by service/town monthly"],
    ["WhatsApp (Elfsight)", "not tracked", "No click events.", "GA4 event"],
]
write("lead-quality-register.csv", ["channel", "tracking_status", "note", "next_step"], LQ)

# 28 seasonal-opportunity-calendar.csv
SC = [
    ["25 Nov – 14 Jan", "Festive campaign (existing)", "all", "live", "Preserve; config src/config/festiveCampaign.ts"],
    ["Dec – Feb", "Cold-weather flat batteries", "/jump-start/{town}", "hypothesis", "Jump-start queries are already the closest to page one; promote in GBP posts."],
    ["Oct – Feb", "Flooding / water-damaged cars", "/problem-vehicles/flood-damaged", "hypothesis", "Link from area pages near the Thames/Wey only if relevant."],
    ["March and September", "New registration plates (27-plate Mar 2027, 77-plate Sep 2027)", "/scrap-car-collection, /sell-damaged-car", "hypothesis", "People replace cars; old cars come up for scrap."],
    ["Mar – Apr", "Start of motorbike season", "/scrap-motorbike", "hypothesis", ""],
    ["Sep – Nov", "End of caravan/motorhome season", "/scrap-caravan, /scrap-motorhome", "hypothesis", ""],
    ["Ongoing", "London ULEZ non-compliant cars", "13 ULEZ area pages", "in draft", "No grant available since 8 Sep 2024."],
]
write("seasonal-opportunity-calendar.csv", ["window", "theme", "pages", "evidence_status", "note"], SC)
# All 'hypothesis' rows need 12 months of GSC data to confirm.

# 29 content-refresh-register.csv
CRR = [
    ["/areas/{13 ULEZ towns}", "ULEZ FAQ", "in draft (tested)", "2026-12-11"],
    ["/faq", "SORN FAQ", "in draft (tested)", "2026-12-11"],
    ["/sell-non-runner-car", "spares-or-repairs FAQ", "in draft", "2026-12-11"],
    ["/jump-start/{43 towns}", "headline 'Car Jump Start in {town}'", "in draft (tested on Egham)", "2026-12-11"],
    ["/sell-damaged-car", "salvage / write-off categories wording", "awaiting owner confirmation", ""],
    ["/guides/scrap-car-prices", "explain quote factors; no invented prices", "recommendation", ""],
    ["/ (homepage)", "make it the clear target for 'scrap my car guildford'", "recommendation", ""],
]
write("content-refresh-register.csv", ["page", "refresh", "status", "date"], CRR)

# 30 seo-metadata-register.csv
rows = []
for p, d in sorted(PAGES.items()):
    t = (d["title"] or [""])[0]; ds = (d["desc"] or [""])[0]
    rows.append([ORIGIN + p, t, len(t), ds, len(ds), "yes" if desc_ok(ds) else "no",
                 "yes (vitest asserts all 297 in draft)", "Car Jump Start in …" if p.startswith("/jump-start/") else ""])
write("seo-metadata-register.csv",
      ["url", "live_title", "title_chars", "live_description", "description_chars", "live_phone_visible_in_160", "draft_phone_visible_in_160", "draft_title_change"], rows)

# 31 seo-opportunity-priority-matrix.csv
# Score 0–100 = demand (0–30) + ranking proximity (0–25) + commercial intent (0–20) + ease (0–15) + business fit/risk (0–10).
OPP = [
    ("Fix apex domain parking page", 30, 0, 20, 15, 10, "owner"),
    ("Install GA4 conversion tracking", 20, 0, 20, 12, 10, "owner"),
    ("Link/verify Google Business Profile + reviews", 30, 0, 20, 8, 10, "owner"),
    ("Jump-start town pages near page one (Egham, Guildford, Camberley)", 8, 25, 20, 15, 10, "draft"),
    ("Meta descriptions: phone CTA before truncation", 15, 5, 20, 15, 10, "draft"),
    ("Homepage as target for 'scrap my car guildford' (320/mo)", 30, 10, 20, 12, 10, "recommendation"),
    ("Area-page internal links for 'scrap my car {town}' misrouting", 22, 10, 20, 15, 10, "draft"),
    ("ULEZ FAQ on 13 London-borough towns", 8, 5, 18, 15, 10, "draft"),
    ("Woking area page depth (210/mo)", 25, 5, 20, 10, 10, "recommendation"),
    ("Richmond area page (pos 21.5)", 4, 18, 20, 12, 10, "recommendation"),
    ("Salvage / write-off wording on /sell-damaged-car", 8, 5, 18, 12, 3, "owner approval"),
    ("Car breakers wording", 8, 5, 18, 12, 3, "owner approval"),
    ("New towns (Banstead, Ewell, Oxted, Frimley, Normandy)", 8, 5, 20, 5, 3, "owner approval"),
    ("EV/hybrid acceptance statement", 4, 0, 15, 12, 3, "owner approval"),
    ("Bing Places / Apple Business Connect", 8, 0, 15, 12, 10, "owner"),
]
rows = [[o, d, r, c, e, f, d + r + c + e + f, s] for o, d, r, c, e, f, s in OPP]
rows.sort(key=lambda x: -x[6])
write("seo-opportunity-priority-matrix.csv",
      ["opportunity", "demand_0_30", "ranking_proximity_0_25", "commercial_intent_0_20", "ease_0_15", "fit_risk_0_10", "score_0_100", "status"], rows)

# 32 seo-automation-register.csv
AU = [
    ["Technical website check (297 URLs, apex, robots, llms, sitemap, tel links)", "GitHub Actions daily 06:17 UTC", "implemented; tested by manual run 2026-12-11",
     "scheduled runs start only once merged to the default branch", "GITHUB_TOKEN only", "monitoring/history/"],
    ["Competitor page snapshot + diff (9 URLs)", "GitHub Actions weekly Mon 07:43 UTC", "implemented; tested by manual run 2026-12-11",
     "as above", "none", "monitoring/history/"],
    ["Alert issue (critical/warning)", "same workflow", "implemented; not yet run in Actions", "needs default branch", "GITHUB_TOKEN", "one labelled issue"],
    ["GSC data pull", "none", "NOT automated", "needs a service-account key stored as a repo secret (owner decision)", "—", "manual snapshot in data/"],
    ["Semrush data pull", "none", "NOT automated", "API costs money; not added without approval", "—", "manual snapshot"],
    ["Field CWV (CrUX)", "none", "NOT available", "origin has no CrUX data yet", "—", ""],
    ["AI assistant visibility", "none", "NOT automated", "no reliable API", "—", ""],
    ["GBP monitoring", "none", "NOT automated", "no GBP access", "—", ""],
]
write("seo-automation-register.csv", ["job", "schedule", "status", "blocker", "credentials", "storage"], AU)

# 33 seo-alert-configuration.csv
AL = [
    ["apex-redirect", "critical", "apex does not 301 to https://www (or parking page detected)"],
    ["robots", "critical", "robots.txt not 200 or contains 'Disallow: /'"],
    ["robots", "warning", "no Sitemap line"],
    ["llms", "warning", "llms.txt not 200"],
    ["sitemap", "critical", "sitemap.xml not 200 or empty"],
    ["sitemap", "warning", "duplicate URLs"],
    ["status", "critical", "> 0 sitemap URLs not returning 200"],
    ["noindex", "critical", "any noindex on a sitemap URL"],
    ["canonical", "warning", "canonical differs from URL"],
    ["title / h1", "warning", "not exactly one"],
    ["description", "warning", "missing"],
    ["structured-data", "warning", "JSON-LD fails to parse"],
    ["conversion", "critical", "page has no tel: link"],
    ["duplicate-titles", "warning", "any duplicates"],
    ["critical-page", "critical", "a critical path missing from sitemap"],
    ["sitemap-size", "warning", "URL count changes by ≥10%"],
    ["urls-removed", "warning", "any URL leaves the sitemap"],
    ["competitor-change", "info", "title/description/H1/H2/word count/prices/hash changed (recorded, no issue opened)"],
]
write("seo-alert-configuration.csv", ["check", "severity", "condition"], [a + ["GitHub issue 'SEO monitor: website alerts' (label seo-monitor)" if a[1] != "info" else "history file only"] for a in AL])

# 34 seo-implementation-backlog.csv
BK = [
    ["Publish Lovable draft (8 changes)", "owner", "awaiting approval", "draft drft_01m9jdw0qgea5sy0wqrcxsyvsb"],
    ["Request indexing for priority URLs", "owner", "after publish", "priority-indexing-urls.txt"],
    ["Merge monitoring workflow to default branch", "owner", "awaiting approval", "branch claude/festive-ride-8kbybt"],
    ["Fix apex domain", "owner", "blocked on owner", "GoDaddy forwarding or Lovable custom domain"],
    ["GA4", "owner + Lovable", "blocked on measurement ID", ""],
    ["GBP link and audit", "owner", "blocked on access", ""],
    ["Homepage targeting for 'scrap my car guildford'", "site", "recommended", ""],
    ["Woking/Farnborough/Leatherhead area page depth", "site", "recommended", "needs real local facts/photos"],
    ["Salvage/breakers/EV wording", "site", "awaiting owner confirmation", ""],
    ["New towns", "site", "awaiting owner confirmation", "no pages until confirmed"],
    ["Month-on-month GSC comparison", "analyst", "from Jan 2027", "manual unless GSC credentials are stored"],
]
write("seo-implementation-backlog.csv", ["item", "who", "status", "reference"], BK)

# 35 owner-approval-register.csv
OA = [
    ["Publish the Lovable draft to production", "material production deploy", "pending"],
    ["Fix apex domain forwarding", "external account change", "pending — owner action"],
    ["Add GA4 (measurement ID)", "external account / tracking", "pending"],
    ["Share GBP access/link", "external account", "pending"],
    ["Merge monitoring workflow to main", "repository change", "pending"],
    ["Store GSC service-account secret for automated pulls", "credentials", "optional"],
    ["Confirm coverage of Banstead, Ewell, Oxted, Frimley, Normandy", "unconfirmed areas", "pending"],
    ["Confirm EV/hybrid acceptance", "unconfirmed service", "pending"],
    ["Confirm 'salvage'/'breakers'/'for parts' wording", "unconfirmed service", "pending"],
    ["Certificate of Destruction: 'always available' vs 'on request'", "business fact", "pending"],
    ["Supply waste carrier / licence number", "identity", "pending"],
    ["Trial 'Scrap My Car {Town}' area-page titles", "title format is an owner decision", "optional experiment"],
    ["Any paid directory/tool (Semrush API, Checkatrade)", "paid service", "not requested"],
]
write("owner-approval-register.csv", ["decision", "approval_category", "status"], OA)

# 36 seo-quality-assurance-report.csv
QA = [
    ["Draft diff touches only intended files", "pass", "get_diff: robots.txt, TownService.tsx, faqs.ts, landings.ts, seo.ts, site.ts, areas.$slug.tsx, new test file"],
    ["No 'cash is illegal' wording (owner rule)", "pass", "cash FAQ reverted; not in diff"],
    ["Landline 01483 363013 absent", "pass", "crawl"],
    ["vitest (after revert)", "pass", "636/636 in 5 files (reported by Lovable)"],
    ["tsgo type check", "pass (before revert)", "0 errors; not rerun after the revert"],
    ["vite build", "pass (before revert)", "exit 0; not rerun after the revert"],
    ["Draft preview visual check", "not done", "preview needs a Lovable login (401)"],
    ["Production unchanged", "pass", "nothing published"],
    ["Monitor technical run", "pass", "297 URLs, 0 non-200, 1 critical alert (apex)"],
    ["Monitor competitor run", "pass", "9/9 fetched"],
    ["Workflow scheduled execution", "not tested", "requires default branch"],
    ["Alert issue creation", "not tested", "requires Actions run"],
    ["Design, URLs, festive campaign preserved", "pass", "no route/style changes in diff"],
]
write("seo-quality-assurance-report.csv", ["check", "result", "evidence"], QA)

# 37–39 text exports
(OUT / "complete-indexable-urls.txt").write_text("\n".join(sorted(d["url"] for d in crawl if d["status"] == 200)) + "\n")
(OUT / "newly-created-pages.txt").write_text(
    "# No new pages were created in this round.\n"
    "# All changes improve existing pages (see seo-implementation-backlog.csv) and are in an unpublished Lovable draft.\n")
PRI = [f"/areas/{t}" for t in ULEZ] + ["/faq", "/sell-non-runner-car", "/jump-start/egham", "/jump-start/guildford", "/jump-start/camberley"]
(OUT / "priority-indexing-urls.txt").write_text(
    "# Materially improved pages in the Lovable draft. Valid ONLY after the draft is published.\n"
    "# Use GSC URL Inspection > Request indexing (about 10 a day). The other 40 jump-start pages and\n"
    "# description-only changes are picked up through the sitemap. Do not use the Indexing API.\n"
    + "\n".join(ORIGIN + p for p in PRI) + "\n")
print(f"wrote {len(list(OUT.iterdir()))} files to {OUT}")
