# Legacy Portal Workflow & Reference Detail

Moved out of `SKILL.md` (v2.0.0) to keep the always-on body lean. These are the phase 0–6 details for the
broader portal sweep that runs *after* the RemoteTed-first daily pipeline. Still valid; consult when scanning
portals other than RemoteTed.

---

## Phase 0: Setup & Validation
1. Camoufox: prefer the **serverless Python context manager** (`from camoufox import Camoufox`) over the
   :9377 HTTP server — no stale tabs, no profile bloat, no mid-session restarts.
2. If using the server: `curl http://localhost:9377/health` → expect `browserConnected: true` after a seed tab.
3. Validate candidate profile loaded (`CV_REPOSITORY_DATABASE.md`).
4. Load `new-scoring-engine` (V6.0.0).
5. Output dir: `~/Downloads/DATA_REPOSITORY/WORKDIR/`

---

## Phase 1: Portal Scanning (SearXNG-first, for non-RemoteTed portals)

**Primary method: SearXNG meta-search** — bypasses Cloudflare/SPA issues by proxying through SearXNG.

```python
web_search_plus(
    query=f"site:{portal} remote \"director\" OR \"head\" OR \"VP\" \"AI\" OR \"digital transformation\" OR \"telecom\"",
    count=10, provider="searxng"
)
```

Extract: job titles (senior keywords), company, salary range, detail URL, posted date.

- **Remotive**: RSS feed is the only reliable source (`https://remotive.com/remote-jobs/feed`, ~34 recent).
- **Dice**: parse listing HTML, `aria-label="View Details for {TITLE}" href="{GUID_URL}"`.
- **DO NOT** mass-`browser_navigate` these portals — it fails on SPA/Cloudflare. Browser only as last resort.

---

## Phase 2: Full JD Extraction

- Navigate to detail page; wait for content load.
- Extract full JD text via `document.body.innerText` (single-line — see the RemoteTed reference for anchor slicing).
- Save to a temp file keyed by URL for scoring.

| Portal | Challenge | Solution |
|--------|-----------|----------|
| flexjobs.com | Paywall on detail | Extract from search results + public preview |
| virtualvocations.com | Cloudflare | Camoufox with stealth; retry with delay |
| careervault.io | Cloudflare (does NOT auto-resolve) | Use snippets or syndicated copies |
| wellfound.com | Login required | Score from search snippet only |
| theladders.com | Paywall | Score from search only |

---

## Phase 3: Scoring rules (7-parameter, max 100)

Load `new-scoring-engine` V6.0.0. Parameters: P1 Domain/Technical (25), P2 Seniority/Experience (15),
P3 Org Fit (15), P4 Education/Credentials (10), P5 Language (10), P6 Logistics/Eligibility (10),
P7 Competitive Realism (15).

**P6 Logistics & Eligibility — HARD RULES**
- US-only remote → 0 (auto-reject)
- US hybrid/onsite → 0 (auto-reject)
- Work from Anywhere → 10
- EU/UK remote → 10 (Czech citizenship)
- Serbia remote → 10 (residence)
- Worldwide remote → 8 (assume US-heavy)

**P3 Org Fit (adapted for non-UN)** — private sector strategic commercial = 8; consulting/professional
services = 8; non-profit/NGO = 7; government = 6.

**P7 Competitive Realism** — rare intersection (candidate's unique combo) = 13–15; strong = 10–12;
good = 8–9; generic = 5–7.

**Verdict** — ≥85 APPLY IMMEDIATELY 🔴 · 75–84 APPLY 🟠 · 65–74 APPLY SELECTIVELY 🟡 ·
50–64 REVIEW/OPPORTUNISTIC 🟢 · <50 SKIP 🔵

---

## Phase 4: Tracker file format

Output: `~/Downloads/DATA_REPOSITORY/WORKDIR/REMOTE_VACANCIES_TRACKER.TXT`

```
=====================================================================
REMOTE VACANCIES TRACKER — User (new-scoring-engine V6.0.0)
Generated: YYYY-MM-DD | Sources: [portal list]
Total unique jobs scanned: N | Deep-scored with full JDs: M | New: +X
=====================================================================
SCORING: P1(25)+P2(15)+P3(15)+P4(10)+P5(10)+P6(10)+P7(15) = 100
LEGEND: 🔴≥85 | 🟠75-84 | 🟡65-74 | 🟢50-64 | 🔵<50
---------------------------------------------------------------------
#  Score  Position Title                  Company      Location   Source   Deadline
---------------------------------------------------------------------

DETAILED ENTRIES (sorted by score)
1. 🟠 [78/100] Position Title
   Company / Location / Source / URL / Contract / Deadline
   SCORE ARITHMETIC: P1(22)+P2(14)+P3(4)+P4(7)+P5(10)+P6(10)+P7(12) = 79  +org adj 0 = 79
   | Parameter | Max | Score | Confidence | Reasoning |
   FLAGS / VERDICT / TRACKER_WRITE
```

---

## Phase 5: Rate limiting & API management
- LLM API calls: max 20/min (sleep/batch)
- Browser requests: max 10 concurrent, 2s delay between page loads
- Rotate portals to avoid rate limits
- Camoufox HTTP server: restart every 10–15 operations (known crash issue) — the serverless context manager
  does not need this and has run 1,100+ fetches in one session.

---

## Phase 6: Output & cleanup
- Write tracker file
- Save JSON backup: `scored_vacancies_YYYYMMDD.json`
- Log summary to console
- Clean up temporary JD files (keep the URL-keyed cache for the next daily run)
