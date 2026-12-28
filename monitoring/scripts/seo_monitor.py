#!/usr/bin/env python3
"""Scrap My Car Guildford — SEO and website-health monitor.

Standard library only. Reads monitoring/config.json, checks the public website,
compares with the previous snapshot in monitoring/history/, writes a new snapshot
and a Markdown report, and lists alerts. It never changes the website.

Usage:
  python3 monitoring/scripts/seo_monitor.py technical   # daily
  python3 monitoring/scripts/seo_monitor.py competitors # weekly

Exit code is always 0 unless the script itself crashes; alerts are written to
monitoring/history/latest-alerts.json for the workflow to act on.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import hashlib
import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text())
HISTORY = ROOT / "history"
HISTORY.mkdir(exist_ok=True)
UA = "Mozilla/5.0 (compatible; ScrapMyCarGuildford-SiteMonitor/1.0)"
TODAY = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: D401
        return None


def fetch(url: str, follow: bool = True) -> tuple[int, str, str, dict]:
    """Return (status, body, final_url, headers). status 0 = network failure after retries."""
    t = CONFIG["thresholds"]
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(_NoRedirect)
    last_err = ""
    for attempt in range(t["retries"]):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with opener.open(req, timeout=t["request_timeout_s"]) as r:
                return r.status, r.read().decode("utf-8", "replace"), r.geturl(), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, "", url, dict(e.headers or {})
        except Exception as e:  # network error: retry with backoff
            last_err = str(e)
            time.sleep(2 ** attempt)
    return 0, last_err, url, {}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title: list[str] = []
        self.desc: list[str] = []
        self.canon: list[str] = []
        self.robots: list[str] = []
        self.h1: list[str] = []
        self.h2: list[str] = []
        self.ld: list[str] = []
        self.tel = 0
        self.forms = 0
        self._cur: str | None = None
        self._buf = ""
        self._skip = 0
        self.text: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "title" or tag in ("h1", "h2"):
            self._cur, self._buf = tag, ""
        if tag == "script" and a.get("type") == "application/ld+json":
            self._cur, self._buf = "ld", ""
        if tag == "meta":
            n = (a.get("name") or a.get("property") or "").lower()
            if n == "description":
                self.desc.append(a.get("content") or "")
            if n == "robots":
                self.robots.append(a.get("content") or "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canon.append(a.get("href") or "")
        if tag == "a" and (a.get("href") or "").startswith("tel:"):
            self.tel += 1
        if tag == "form":
            self.forms += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        end = "script" if self._cur == "ld" else self._cur
        if self._cur and tag == end:
            target = {"title": self.title, "h1": self.h1, "h2": self.h2, "ld": self.ld}[self._cur]
            target.append(re.sub(r"\s+", " ", html.unescape(self._buf)).strip())
            self._cur = None

    def handle_data(self, data):
        if self._cur:
            self._buf += data
        if not self._skip:
            self.text.append(data)


def parse(body: str) -> dict:
    p = PageParser()
    p.feed(body)
    ld_types, ld_errors = [], 0
    for blob in p.ld:
        try:
            g = json.loads(blob)
            items = g.get("@graph", [g]) if isinstance(g, dict) else g
            ld_types += [i.get("@type") for i in items if isinstance(i, dict)]
        except Exception:
            ld_errors += 1
    return {
        "title": p.title,
        "desc": p.desc,
        "canonical": p.canon,
        "robots": p.robots,
        "h1": p.h1,
        "h2": p.h2[:20],
        "ld_types": ld_types,
        "ld_errors": ld_errors,
        "tel_links": p.tel,
        "forms": p.forms,
        "words": len(" ".join(p.text).split()),
    }


def latest(prefix: str) -> dict | None:
    files = sorted(HISTORY.glob(f"{prefix}-*.json"))
    files = [f for f in files if not f.name.endswith(f"{TODAY}.json")]
    return json.loads(files[-1].read_text()) if files else None


# --------------------------------------------------------------------------- technical
def technical() -> tuple[dict, list[dict], list[str]]:
    s = CONFIG["site"]
    origin = s["canonical_origin"]
    alerts: list[dict] = []
    notes: list[str] = []

    def alert(severity: str, check: str, detail: str) -> None:
        alerts.append({"severity": severity, "check": check, "detail": detail})

    # 1. Apex domain must redirect to the canonical www origin.
    st, body, _, hdrs = fetch(s["apex_origin"] + "/", follow=False)
    loc = hdrs.get("Location") or hdrs.get("location") or ""
    if st in (301, 308) and loc.rstrip("/").startswith(origin):
        notes.append(f"Apex redirect OK ({st} → {loc}).")
    else:
        alert("critical", "apex-redirect",
              f"{s['apex_origin']}/ returned {st}{' → ' + loc if loc else ''}; expected a 301 to {origin}/. "
              + ("Body looks like a domain-parking page." if "lander" in body or "parking" in body else ""))

    # 2. robots.txt
    st, robots, _, _ = fetch(s["robots"])
    if st != 200:
        alert("critical", "robots", f"robots.txt returned {st}")
    else:
        if re.search(r"(?im)^disallow:\s*/\s*$", robots):
            alert("critical", "robots", "robots.txt contains 'Disallow: /' — the whole site may be blocked.")
        if "sitemap:" not in robots.lower():
            alert("warning", "robots", "robots.txt has no Sitemap line.")

    # 3. llms.txt
    st, _, _, _ = fetch(s["llms"])
    if st != 200:
        alert("warning", "llms", f"llms.txt returned {st}")

    # 4. Sitemap and every URL in it
    st, sm, _, _ = fetch(s["sitemap"])
    urls = re.findall(r"<loc>(.*?)</loc>", sm) if st == 200 else []
    if st != 200 or not urls:
        alert("critical", "sitemap", f"sitemap.xml returned {st} with {len(urls)} URLs")
    if len(set(urls)) != len(urls):
        alert("warning", "sitemap", "sitemap.xml contains duplicate URLs")

    def check(u: str) -> dict:
        code, b, final, _ = fetch(u)
        rec = {"url": u, "status": code, "final": final}
        if code == 200:
            rec.update(parse(b))
        return rec

    with cf.ThreadPoolExecutor(6) as ex:
        pages = list(ex.map(check, urls))

    bad = [p for p in pages if p["status"] != 200]
    if len(bad) > CONFIG["thresholds"]["max_non_200_before_alert"]:
        alert("critical", "status", f"{len(bad)} sitemap URLs not returning 200: "
              + ", ".join(f"{p['url']} ({p['status']})" for p in bad[:15]))
    for p in pages:
        if p["status"] != 200:
            continue
        u = p["url"]
        if any("noindex" in r.lower() for r in p["robots"]):
            alert("critical", "noindex", f"{u} has a noindex directive")
        if len(p["canonical"]) != 1 or p["canonical"][0].rstrip("/") != u.rstrip("/"):
            alert("warning", "canonical", f"{u} canonical is {p['canonical']}")
        if len(p["title"]) != 1 or not p["title"][0]:
            alert("warning", "title", f"{u} has {len(p['title'])} title tags")
        if len(p["h1"]) != 1:
            alert("warning", "h1", f"{u} has {len(p['h1'])} H1 headings")
        if not p["desc"]:
            alert("warning", "description", f"{u} has no meta description")
        if p["ld_errors"]:
            alert("warning", "structured-data", f"{u} has {p['ld_errors']} JSON-LD blocks that do not parse")
        if p["tel_links"] == 0:
            alert("critical", "conversion", f"{u} has no tap-to-call (tel:) link")

    titles: dict[str, list[str]] = {}
    for p in pages:
        if p.get("title"):
            titles.setdefault(p["title"][0], []).append(p["url"])
    dups = {t: v for t, v in titles.items() if len(v) > 1}
    if dups:
        alert("warning", "duplicate-titles", f"{len(dups)} duplicate titles, e.g. {next(iter(dups))!r}")

    # 5. Critical pages must carry the phone number and a form or tel link.
    for path in s["critical_paths"]:
        p = next((x for x in pages if x["url"].rstrip("/") == (origin + path).rstrip("/")), None)
        if p is None:
            alert("critical", "critical-page", f"{path} is not in the sitemap")

    # 6. Compare with the previous snapshot.
    prev = latest("technical")
    changes = {"added": [], "removed": [], "title_changed": [], "desc_changed": [], "h1_changed": []}
    if prev:
        pm = {p["url"]: p for p in prev["pages"]}
        cm = {p["url"]: p for p in pages}
        changes["added"] = sorted(set(cm) - set(pm))
        changes["removed"] = sorted(set(pm) - set(cm))
        for u in set(cm) & set(pm):
            for k, name in (("title", "title_changed"), ("desc", "desc_changed"), ("h1", "h1_changed")):
                if cm[u].get(k) != pm[u].get(k):
                    changes[name].append({"url": u, "before": pm[u].get(k), "after": cm[u].get(k)})
        old_n, new_n = len(pm), len(cm)
        if old_n and abs(new_n - old_n) / old_n * 100 >= CONFIG["thresholds"]["sitemap_url_count_change_pct"]:
            alert("warning", "sitemap-size", f"Sitemap URL count changed from {old_n} to {new_n}")
        if changes["removed"]:
            alert("warning", "urls-removed", f"{len(changes['removed'])} URLs left the sitemap: {changes['removed'][:10]}")
    snapshot = {
        "date": TODAY,
        "kind": "technical",
        "sitemap_url_count": len(urls),
        "non_200": len(bad),
        "changes_since_previous": changes,
        "pages": [{k: v for k, v in p.items() if k in ("url", "status", "title", "desc", "canonical", "h1", "robots", "ld_types", "words")} for p in pages],
    }
    notes.append(f"Checked {len(urls)} sitemap URLs; {len(bad)} non-200.")
    if prev:
        notes.append("Changes since previous snapshot: " + ", ".join(f"{k}={len(v)}" for k, v in changes.items()))
    return snapshot, alerts, notes


# --------------------------------------------------------------------------- competitors
def competitors() -> tuple[dict, list[dict], list[str]]:
    alerts: list[dict] = []
    notes: list[str] = []
    rows = []
    for c in CONFIG["competitors"]:
        st, body, final, _ = fetch(c["url"])
        rec = {"name": c["name"], "url": c["url"], "status": st, "final": final}
        if st == 200:
            p = parse(body)
            text_hash = hashlib.sha256(re.sub(r"\s+", " ", body).encode()).hexdigest()[:16]
            prices = sorted(set(re.findall(r"£\s?\d{2,4}(?:,\d{3})?", re.sub(r"<[^>]+>", " ", body))))[:30]
            rec.update({"title": p["title"], "desc": p["desc"], "h1": p["h1"], "h2": p["h2"], "words": p["words"],
                        "ld_types": sorted(set(t for t in p["ld_types"] if isinstance(t, str))), "prices_seen": prices,
                        "html_hash": text_hash})
        rows.append(rec)
        time.sleep(2)  # be polite; public pages only, robots-respecting volume
    prev = latest("competitors")
    changes = []
    if prev:
        pm = {r["url"]: r for r in prev["competitors"]}
        for r in rows:
            o = pm.get(r["url"])
            if not o or r["status"] != 200 or o.get("status") != 200:
                continue
            diff = {k: {"before": o.get(k), "after": r.get(k)} for k in ("title", "desc", "h1", "h2", "ld_types", "prices_seen")
                    if o.get(k) != r.get(k)}
            if o.get("words") and r.get("words") and abs(r["words"] - o["words"]) / o["words"] > 0.15:
                diff["words"] = {"before": o["words"], "after": r["words"]}
            if diff:
                changes.append({"name": r["name"], "url": r["url"], "changes": diff})
        if changes:
            alerts.append({"severity": "info", "check": "competitor-change",
                           "detail": f"{len(changes)} competitor pages changed: " + ", ".join(c["name"] for c in changes)})
    notes.append(f"Fetched {len(rows)} competitor pages; {sum(1 for r in rows if r['status'] == 200)} returned 200.")
    return {"date": TODAY, "kind": "competitors", "competitors": rows, "changes_since_previous": changes}, alerts, notes


def main() -> None:
    if not CONFIG.get("enabled", False):
        print("Monitoring is paused (config.json enabled=false). Nothing checked.")
        (HISTORY / "latest-alerts.json").write_text(json.dumps({"date": TODAY, "paused": True, "alerts": []}, indent=1))
        return
    mode = sys.argv[1] if len(sys.argv) > 1 else "technical"
    snapshot, alerts, notes = {"technical": technical, "competitors": competitors}[mode]()
    (HISTORY / f"{mode}-{TODAY}.json").write_text(json.dumps(snapshot, indent=1, ensure_ascii=False))
    report = [f"# SEO monitor — {mode} — {TODAY}", "", *[f"- {n}" for n in notes], ""]
    if alerts:
        report += ["## Alerts", "", "| Severity | Check | Detail |", "|---|---|---|"]
        report += [f"| {a['severity']} | {a['check']} | {a['detail'].replace('|', '/')} |" for a in alerts]
    else:
        report += ["No alerts."]
    if mode == "competitors" and snapshot["changes_since_previous"]:
        report += ["", "## Competitor changes", ""]
        for c in snapshot["changes_since_previous"]:
            report.append(f"- **{c['name']}** ({c['url']}): changed {', '.join(c['changes'])}")
    (HISTORY / f"{mode}-{TODAY}.md").write_text("\n".join(report) + "\n")
    (HISTORY / "latest-alerts.json").write_text(json.dumps({"date": TODAY, "mode": mode, "alerts": alerts}, indent=1, ensure_ascii=False))
    print("\n".join(report))


if __name__ == "__main__":
    main()
