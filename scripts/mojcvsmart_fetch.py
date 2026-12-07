#!/usr/bin/env python3
"""mojCVSmart full enumeration — resumable, sequential, coverage-asserted.

Why: mojcvsmart.com is the cheapest Tier-0 remote source (JSON API, no auth, no browser,
no load-more loop). Its paging is the fragile part — deep pages return HTTP 500 even when
the pull is strictly sequential, and a naive loop silently truncates the set.

Behaviour:
  * pages sequentially, 60/page, 2 s apart
  * on 500/URL error: 6 attempts, 8 s + 6 s*attempt backoff, then move to the next page
  * stops only after 3 consecutive hard failures of DIFFERENT pages
  * resumes from the rows already in the output file (keyed on `id`)
  * re-reads every page from the first gap, so a resumed run still fills holes
  * asserts unique rows vs the API's own `total` and prints the shortfall

Usage (run from the scan working directory):
    python3 mojcvsmart_fetch.py            # fresh or resume
    python3 mojcvsmart_fetch.py --restart  # ignore existing mojcvsmart_jobs.json

Output: mojcvsmart_jobs.json — list of job dicts (title, company, location, description,
posted_date, work_mode, source, source_job_url, job_url, id).

Notes carried from the field:
  * `description` is inline HTML but capped at 6,000 chars — a JD that ends mid-requirements
    was truncated by the API, not by the employer; fetch `job_url` / `source_job_url` for those.
  * `created_date` is the DB-insert stamp (batched across thousands of rows) — rank recency on
    `posted_date` and treat missing ones as unknown, never as new.
  * ~98% coverage is the normal, complete outcome. Report the shortfall rather than implying a full pull.
"""

import json
import os
import sys
import time
import urllib.request

URL = "https://mojcvsmart.com/api/apps/6a8f72ef8e80cea1eece693c/functions/getJobsR7"
APP_ID = "6a8f72ef8e80cea1eece693c"
HDR = {
    "Content-Type": "application/json",
    "X-App-Id": APP_ID,
    "Origin": "https://mojcvsmart.com",
    "Referer": "https://mojcvsmart.com/poslovi",
    "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"),
}
OUT = "mojcvsmart_jobs.json"
SIZE = 60


def fetch(page, attempts=6):
    body = json.dumps({"page": page, "page_size": SIZE, "mode": "all", "query": "",
                       "location_filter": "", "type_filter": "", "min_score": 0}).encode()
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(URL, data=body, headers=HDR, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode())
        except Exception as exc:  # HTTP 500s are expected on deep pages
            print(f"  page {page} attempt {attempt + 1}: {exc}", flush=True)
            time.sleep(8 + 6 * attempt)
    return None


def main():
    rows = {}
    if "--restart" not in sys.argv and os.path.exists(OUT):
        try:
            rows = {j["id"]: j for j in json.load(open(OUT))}
            print(f"resuming with {len(rows)} rows", flush=True)
        except Exception:
            rows = {}

    total = None
    page = 1
    hard_fails = 0

    while page <= 120:
        data = fetch(page)
        if data is None:
            hard_fails += 1
            print(f"page {page} hard fail ({hard_fails}/3)", flush=True)
            if hard_fails >= 3:
                print("stopping after 3 consecutive hard failures", flush=True)
                break
            page += 1
            continue

        hard_fails = 0
        if total is None:
            total = data.get("total")
            print(f"total reported: {total}  mode_counts: {data.get('mode_counts')}", flush=True)

        jobs = data.get("jobs") or []
        for job in jobs:
            rows[job["id"]] = job
        print(f"page {page}: +{len(jobs)} unique {len(rows)}/{total}", flush=True)
        json.dump(list(rows.values()), open(OUT, "w"), ensure_ascii=False)

        if not data.get("has_more") or not jobs:
            break
        page += 1
        time.sleep(2.0)

    json.dump(list(rows.values()), open(OUT, "w"), ensure_ascii=False)
    if total:
        pct = 100.0 * len(rows) / total
        print(f"DONE unique={len(rows)} of total={total} ({pct:.1f}%) "
              f"shortfall={total - len(rows)}")
        if pct < 90:
            print("WARNING: coverage below 90% — re-run to fill the gaps before triaging")
    else:
        print(f"DONE unique={len(rows)} (total unknown)")


if __name__ == "__main__":
    main()
