#!/usr/bin/env python3
"""Batch-fetch full JDs for a shortlisted set of board jobs (no browser).

For a company-list post every shortlist row resolves to a board API, and BOTH
main boards return every job's full text in ONE call per company:
  Greenhouse  GET boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true
  Ashby       GET api.ashbyhq.com/posting-api/job-board/{slug}  (descriptionPlain inline)
So the whole shortlist costs one request per company -- no per-job fetch, no browser.

Spec file (JSON):
  {"ashby": {"crusoe": ["<job-uuid>", ...]},
   "greenhouse": {"coreweave": ["4686665006", ...]}}

Usage:
  python3 board_jd_fetch.py spec.json OUT_DIR
  python3 board_jd_fetch.py spec.json OUT_DIR --clauses

--clauses re-scans OUT_DIR and prints each job's header plus only the
location/residence/work-auth lines, skipping EEO boilerplate -- a naive grep
across JDs is drowned in equal-opportunity text. Lines about authorization to
work are deliberately KEPT: they are the gate itself.

An id absent from the live board is printed as MISSING with a warning to re-check
the transcription first: a by-id lookup with one wrong digit returns a valid JSON
of null fields, not an error, and reads exactly like a withdrawal.
"""

import argparse
import html
import json
import pathlib
import re
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

GATE = re.compile(r"(?i)(location\b|based in|this role is based|relocat|remote\b|"
                  r"authori[sz]ation|eligible|right to work|visa\b|must (be|live|reside)|"
                  r"office|onsite|hybrid|United States|\bUS\b|\bUSA\b|EMEA|Europe|"
                  r"London|Dublin|Ireland|country|region)")
SKIP = re.compile(r"(?i)(equal opportunity|without regard|protected by law|discrimination|"
                  r"diversity|benefits package|pay-transparency|compensation that reflects)")


def _get(url, timeout=30):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout))


def strip_html(h):
    h = re.sub(r"<br\s*/?>", "\n", h)
    h = re.sub(r"</(p|div|li|ul|ol|h[1-6]|tr)>", "\n", h)
    h = re.sub(r"<[^>]+>", " ", h)
    h = html.unescape(h)
    return re.sub(r"[ \t]+", " ", h).strip()


def fetch(spec, out):
    manifest, missing = [], []
    for slug, ids in (spec.get("ashby") or {}).items():
        try:
            data = _get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
        except Exception as e:
            print(f"ASHBY {slug}: FAIL {e}"); continue
        by_id = {j["id"]: j for j in data.get("jobs", [])}
        for jid in ids:
            j = by_id.get(jid)
            if not j:
                missing.append(f"ASH:{slug} {jid}"); continue
            meta = {"src": f"ASH:{slug}", "title": j["title"], "loc": j.get("location"),
                    "remote": j.get("isRemote"), "url": j.get("jobUrl"), "id": jid}
            body = j.get("descriptionPlain") or strip_html(j.get("descriptionHtml") or "")
            (out / f"ASH_{slug}_{jid[:8]}.txt").write_text(
                f"{meta['title']}\nLOC: {meta['loc']} | REMOTE: {meta['remote']}\n"
                f"URL: {meta['url']}\n\n{body}")
            manifest.append(meta)
    for board, ids in (spec.get("greenhouse") or {}).items():
        try:
            data = _get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true")
        except Exception as e:
            print(f"GH {board}: FAIL {e}"); continue
        by_id = {str(j["id"]): j for j in data.get("jobs", [])}
        for jid in ids:
            j = by_id.get(str(jid))
            if not j:
                missing.append(f"GH:{board} {jid}"); continue
            loc = (j.get("location") or {}).get("name", "")
            meta = {"src": f"GH:{board}", "title": j["title"], "loc": loc,
                    "remote": None, "url": j.get("absolute_url"), "id": str(jid)}
            (out / f"GH_{board}_{jid}.txt").write_text(
                f"{meta['title']}\nLOC: {loc}\nURL: {meta['url']}\n\n"
                f"{strip_html(j.get('content') or '')}")
            manifest.append(meta)
    (out / "_manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"{len(manifest)} JDs -> {out}")
    for m in missing:
        print(f"MISSING {m} -- re-check the id against a fresh board listing before "
              f"concluding the posting was withdrawn (a wrong digit returns nulls, not an error).")
    return missing


def clauses(out):
    for f in sorted(out.glob("*.txt")):
        if f.name.startswith("_"):
            continue
        lines = f.read_text().splitlines()
        print(f"\n=== {f.stem}\n  " + " | ".join(l for l in lines[:4] if l))
        for i, l in enumerate(lines[4:], start=5):
            s = l.strip()
            if len(s) >= 15 and GATE.search(s) and not SKIP.search(s):
                print(f"  L{i}: {s[:260]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?", help="JSON: {ashby:{slug:[ids]},greenhouse:{board:[ids]}}")
    ap.add_argument("out", nargs="?", help="output directory")
    ap.add_argument("--clauses", action="store_true", help="re-print residence clauses from OUT_DIR")
    a = ap.parse_args()
    if not a.out:
        ap.error("OUT_DIR required")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.clauses:
        clauses(out); return 0
    if not a.spec:
        ap.error("spec.json required (or use --clauses)")
    spec = json.loads(pathlib.Path(a.spec).read_text())
    fetch(spec, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
