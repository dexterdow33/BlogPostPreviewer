#!/usr/bin/env python3
"""Fill in titles and sponsors for an archived session from the General Court's bill pages.

The General Court's data dump carries only the current session, so the 2025 file in this
tracker was rebuilt from docket rows and has no titles or sponsors. Each 2025 bill still has a
page in the General Court's bill status system:

    https://gc.nh.gov/bill_status/legacy/bs2016/bill_status.aspx?lsr=<lsr>&sy=<session>&sortoption=&txtsessionyear=<session>&txtbillnumber=<bill id>

This script reads those pages slowly, saves what it parsed to data/raw/backfill_<session>.json
(so a run that stops part-way picks up where it left off), and merges title and sponsors into
data/nh_bills_<session>.json. Status, outcome and docket come from the docket file as before.

The General Court asks automated clients to use the site between 9 p.m. and 6 a.m. Eastern.
Outside that window the script fetches nothing unless --force is given; it still merges what it
has already saved.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_nh_bills as fb  # noqa: E402  (BEATS, story_leads, USER_AGENT)

PAGE = ("https://gc.nh.gov/bill_status/legacy/bs2016/bill_status.aspx?lsr={lsr}&sy={s}"
        "&sortoption=&txtsessionyear={s}&txtbillnumber={bill}")
DISTRICT = re.compile(r"^(House|Senate)\s+district\s+(\d+)\s*,\s*([A-Za-z]{1,3})?\s*$", re.I)
PARSER_VERSION = 1


# --------------------------------------------------------------------------- parsing
class _Tokens(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ev: list[tuple] = []

    def handle_starttag(self, tag, attrs):
        self.ev.append(("start", tag, dict(attrs)))

    def handle_endtag(self, tag):
        self.ev.append(("end", tag, None))

    def handle_data(self, data):
        t = " ".join(data.split())
        if t:
            self.ev.append(("data", t, None))


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def parse_page(text: str) -> dict:
    """Return {h1, title, title_note, sponsors:[{name, href, chamber, district, party, primary}]}."""
    p = _Tokens()
    p.feed(text)
    ev = p.ev
    out: dict = {"h1": "", "title": "", "title_note": "", "sponsors": []}

    # h1: the bill number
    for i, (kind, tag, _) in enumerate(ev):
        if kind == "start" and tag == "h1":
            parts = []
            for kind2, val2, _ in ev[i + 1:]:
                if kind2 == "end" and val2 == "h1":
                    break
                if kind2 == "data":
                    parts.append(val2)
            out["h1"] = "".join(parts).replace(" ", "")[:20]
            break

    # title: the text after "Bill Title:", up to the end of its paragraph
    for i, (kind, val, _) in enumerate(ev):
        if kind == "data" and val.rstrip(":").strip().lower() == "bill title":
            parts = []
            for kind2, val2, _ in ev[i + 1:]:
                if kind2 == "end" and val2 in ("p", "div", "section"):
                    break
                if kind2 == "start" and val2 in ("h2", "p", "section"):
                    break
                if kind2 == "data":
                    parts.append(val2)
            title = html.unescape(" ".join(parts)).strip()
            m = re.match(r"^\(([^)]*)\)\s*(.*)$", title, re.S)
            if m:
                out["title_note"], title = m.group(1).strip(), m.group(2).strip()
            out["title"] = title
            break

    # sponsors: from the "Sponsors" heading to the next h2. A name is the text before a
    # "House district 4, R" line; "Prime sponsor" marks the sponsor just above it.
    start = None
    for i, (kind, val, _) in enumerate(ev):
        if kind == "data" and val.strip().lower() == "sponsors":
            # must sit inside an h2
            if any(e[0] == "start" and e[1] == "h2" for e in ev[max(0, i - 3):i]):
                start = i + 1
                break
    if start is not None:
        pending_name, pending_href, href = None, None, None
        for kind, val, attrs in ev[start:]:
            if kind == "start" and val == "h2":
                break
            if kind == "start" and val == "a":
                href = (attrs or {}).get("href") or ""
                continue
            if kind == "end" and val == "a":
                href = None
                continue
            if kind != "data":
                continue
            m = DISTRICT.match(val)
            if m and pending_name:
                out["sponsors"].append({"name": pending_name, "href": pending_href or "", "chamber": m.group(1).title(),
                                        "district": m.group(2), "party": (m.group(3) or "").upper(), "primary": False})
                pending_name, pending_href = None, None
            elif val.lower().startswith("prime sponsor"):
                if out["sponsors"]:
                    out["sponsors"][-1]["primary"] = True
            else:
                pending_name, pending_href = val, href
    return out


# --------------------------------------------------------------------------- sponsors
def match_sponsor(sp: dict, roster: dict, by_seat: dict) -> str:
    """Roster id for a sponsor parsed from a bill page, or "" when there is no single match."""
    last = _norm(sp["name"].split()[-1]) if sp["name"].split() else ""
    m = re.search(r"member=(\d+)", sp.get("href", ""))
    if m and int(m.group(1)) > 400000:
        cand = str(int(m.group(1)) - 400000)
        if cand in roster and _norm(roster[cand].get("last", "")) == last:
            return cand
    body = "H" if sp["chamber"] == "House" else "S"
    toks = sp["name"].split()
    # Try the last one, two and three words, for last names such as "Perkins Kwoka".
    for n in (1, 2, 3):
        if len(toks) > n or (n == 1 and toks):
            hits = by_seat.get((body, sp["district"], _norm("".join(toks[-n:]))), [])
            if len(hits) == 1:
                return hits[0]
    return ""


# --------------------------------------------------------------------------- fetching
def fetch(url: str, timeout: int = 60, retries: int = 3) -> str | None:
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": fb.USER_AGENT, "Accept": "text/html"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url}", flush=True)
            if e.code == 404:
                return None
        except Exception as e:  # noqa: BLE001
            print(f"  error {e!r} {url} (attempt {attempt}/{retries})", flush=True)
        time.sleep(10 * attempt)
    return None


def in_window(now: dt.datetime) -> bool:
    h = now.astimezone(ZoneInfo("America/New_York")).hour
    return h >= 21 or h < 6


# --------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="2025")
    ap.add_argument("--out", default="data")
    ap.add_argument("--limit", type=int, default=500, help="most pages to fetch this run")
    ap.add_argument("--delay", type=float, default=3.0, help="seconds between requests")
    ap.add_argument("--minutes", type=float, default=45, help="stop fetching after this many minutes")
    ap.add_argument("--force", action="store_true", help="fetch outside 9 p.m.-6 a.m. Eastern")
    ap.add_argument("--merge-only", action="store_true")
    args = ap.parse_args()

    s = args.session
    path = os.path.join(args.out, f"nh_bills_{s}.json")
    cache_path = os.path.join(args.out, "raw", f"backfill_{s}.json")
    payload = json.load(open(path, encoding="utf-8"))
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {"session": s, "pages": {}}
    pages: dict = cache["pages"]
    failed: dict = cache.setdefault("failed", {})
    roster = (json.load(open(os.path.join(args.out, "legislators.json"), encoding="utf-8")).get("roster") or {})
    by_seat: dict = collections.defaultdict(list)
    for emp, l in roster.items():
        by_seat[(l.get("body"), str(l.get("district", "")).lstrip("0"), _norm(l.get("last", "")))].append(emp)

    now = dt.datetime.now(dt.timezone.utc)
    todo = [b for b in payload["bills"] if b.get("lsr") and b.get("bill_id") and b["lsr"] not in pages and failed.get(b["lsr"], 0) < 3]
    print(f"{s}: {len(payload['bills'])} bills, {len(pages)} pages saved, {len(todo)} to fetch", flush=True)
    if not todo and payload.get("backfilled_at") and not args.merge_only:
        print("Backfill complete; nothing to do.", flush=True)
        return 0

    fetched = bad = 0
    if todo and not args.merge_only:
        if not args.force and not in_window(now):
            print("Outside 9 p.m.-6 a.m. Eastern: not fetching. Merging saved pages only.", flush=True)
        else:
            t0 = time.time()
            for b in todo[: args.limit]:
                if time.time() - t0 > args.minutes * 60:
                    print("Time budget reached; the next run continues.", flush=True)
                    break
                url = PAGE.format(lsr=b["lsr"], s=s, bill=b["bill_id"])
                text = fetch(url)
                fetched += 1
                if text is None:
                    bad += 1
                    failed[b["lsr"]] = failed.get(b["lsr"], 0) + 1
                else:
                    p = parse_page(text)
                    ok = p["h1"].upper() == b["bill_id"].upper() and bool(p["title"])
                    if not ok:
                        bad += 1
                        failed[b["lsr"]] = failed.get(b["lsr"], 0) + 1
                        print(f"  {b['bill_id']}: page did not parse (h1={p['h1']!r}, title={bool(p['title'])})", flush=True)
                    else:
                        p.update({"url": url, "read_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "parser": PARSER_VERSION})
                        pages[b["lsr"]] = p
                # Stop early if the page layout is not what the parser expects.
                if fetched >= 10 and bad / fetched > 0.3:
                    print(f"FATAL: {bad} of the first {fetched} pages failed to parse; stopping without changes.", file=sys.stderr)
                    return 3
                time.sleep(args.delay)
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)
            json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print(f"Fetched {fetched} pages ({bad} failed). Saved {len(pages)} of {len(payload['bills'])}.", flush=True)

    # ---- merge -------------------------------------------------------------------------
    unmatched = collections.Counter()
    filled = 0
    for b in payload["bills"]:
        p = pages.get(b.get("lsr"))
        if not p or p.get("h1", "").upper() != b["bill_id"].upper():
            continue
        b["title"], b["title_note"] = p["title"], p.get("title_note", "")
        sponsors = []
        for sp in p["sponsors"]:
            emp = match_sponsor(sp, roster, by_seat)
            if not emp:
                unmatched[f"{sp['name']} ({sp['chamber']} {sp['district']}, {sp['party']})"] += 1
            sponsors.append({"id": emp, "name": roster[emp]["name"] if emp else sp["name"],
                             "party": sp["party"] or (roster.get(emp, {}).get("party", "")), "primary": sp["primary"]})
        b["sponsors"] = sponsors
        b["prime_sponsor"] = next((x["name"] for x in sponsors if x["primary"]), sponsors[0]["name"] if sponsors else "")
        b["prime_party"] = next((x["party"] for x in sponsors if x["primary"]), "")
        b["bipartisan"] = len({x["party"] for x in sponsors if x["party"] in ("R", "D")}) == 2
        beats = set()
        for beat, spec in fb.BEATS.items():
            if b["subject_code"] in spec["codes"] or any(re.search(w, b["title"], re.I) for w in spec["words"]):
                beats.add(beat)
        b["beats"] = sorted(beats)
        b["title_source"] = "bill_status_page"
        filled += 1

    titled = sum(1 for b in payload["bills"] if b["title"])
    payload["counts"]["with_title"] = titled
    if titled >= len(payload["bills"]) * 0.5:
        read = sorted(p["read_at"][:10] for p in pages.values() if p.get("read_at"))
        payload["session_note"] = ""
        payload["title_source_note"] = (
            "Titles and sponsors for this session come from each bill's page in the General Court's bill status system"
            + (f", read {read[0]} to {read[-1]}" if read and read[0] != read[-1] else (f", read {read[0]}" if read else ""))
            + ", because the General Court's data dump no longer carries them. Outcomes and dockets come from the docket file.")
    as_of = dt.date.fromisoformat(payload.get("as_of") or now.date().isoformat())
    payload["story_leads"] = fb.story_leads(payload["bills"], as_of, {}, roster, s)
    payload["backfilled_at"] = now.isoformat(timespec="seconds")
    json.dump(payload, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    # index.json is left to the nightly refresh, which reads this file's counts; the two jobs
    # then never write the same file.
    rep = [f"# Backfill report, {s} session", "", f"Run {now.isoformat(timespec='seconds')}.",
           f"- bills in file: {len(payload['bills'])}", f"- pages saved: {len(pages)}", f"- bills with title: {titled}",
           f"- sponsors not matched to a roster ID (shown by name and party only): {sum(unmatched.values())}", ""]
    rep += [f"  - {k}: {v} bills" for k, v in unmatched.most_common()]
    missing = [b["bill_id"] for b in payload["bills"] if not b["title"]]
    rep += ["", f"Bills still without a title ({len(missing)}): " + ", ".join(missing[:200])]
    open(os.path.join(args.out, "raw", f"_backfill_{s}_report.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep[:8]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
