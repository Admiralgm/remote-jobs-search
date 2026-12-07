#!/usr/bin/env python3
"""Bulk-probe a list of company names across Greenhouse / Ashby / Lever.

Why: a "list of N companies hiring" post (LinkedIn, newsletter, aggregator) is a
list of COMPANY TARGETS, not job boards and not a vacancy roundup. Their ATS
board APIs usually resolve from a guessed slug, so one parallel call decides
which companies have live senior roles -- instead of opening N career pages in a
browser. Expect most to be US-only; the probe is what makes that verifiable.

Usage:
    python3 ats_board_probe.py rogo remote zapier oyster toggl
    python3 ats_board_probe.py --file companies.txt
    python3 ats_board_probe.py --file companies.txt --all      # include non-senior titles

Output: per-slug resolved board + live job count, then the senior-filtered rows
(Greenhouse uses content=true separately for the full JD).

Lever: use the v0 endpoint -- v1 returns 401.
"""

import argparse
import concurrent.futures as cf
import json
import re
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

SENIOR = re.compile(r"\b(director|head of|vice president|\bvp\b|chief|cto|coo|cio|caio|managing director)\b", re.I)
DROP = re.compile(r"\b(intern|internship|junior|coordinator|assistant)\b", re.I)


def _get(url, timeout=20):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout))


def greenhouse(slug):
    d = _get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
    return [("GH", slug, j.get("title", ""), (j.get("location") or {}).get("name", ""),
             j.get("absolute_url", "")) for j in d.get("jobs", [])]


def ashby(slug):
    d = _get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
    return [("ASH", slug, j.get("title", ""),
             (j.get("location") or "") + (" [remote]" if j.get("isRemote") else ""),
             j.get("jobUrl", "")) for j in d.get("jobs", [])]


def lever(slug):
    d = _get(f"https://api.lever.co/v0/postings/{slug}?mode=json")  # v1 -> 401
    return [("LEV", slug, j.get("text", ""), (j.get("categories") or {}).get("location", ""),
             j.get("hostedUrl", "")) for j in d if isinstance(j, dict)]


def probe(slug):
    rows = []
    for fn in (greenhouse, ashby, lever):
        try:
            rows += fn(slug)
        except Exception:
            pass
    return slug, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--file", help="file with one slug/company name per line")
    ap.add_argument("--all", action="store_true", help="print every title, not just senior ones")
    a = ap.parse_args()

    slugs = list(a.slugs)
    if a.file:
        with open(a.file) as fh:
            slugs += [ln.strip().lower().replace(" ", "") for ln in fh if ln.strip()]
    if not slugs:
        ap.error("no slugs given")

    grand = []
    with cf.ThreadPoolExecutor(min(20, max(1, len(slugs)))) as ex:
        for slug, rows in ex.map(probe, slugs):
            boards = sorted({r[0] for r in rows})
            print(f"{slug:28s} {'+'.join(boards) or '-':10s} {len(rows):5d} live")
            grand += rows

    print("\n--- senior-filtered ---")
    for src, slug, title, loc, url in grand:
        if a.all or (SENIOR.search(title) and not DROP.search(title)):
            print(f"{src}:{slug:22s} {title[:70]:70s} {loc[:45]:45s} {url}")


if __name__ == "__main__":
    sys.exit(main())
