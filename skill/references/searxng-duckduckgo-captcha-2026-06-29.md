# SearXNG DuckDuckGo CAPTCHA Outage — 2026-06-29

## Symptom

SearXNG returns 0 results for ALL queries. The JSON API responds with:

```json
{"query": "...", "results": [], "engines": [], ...}
```

The SearXNG Docker logs show:

```
searx.exceptions.SearxEngineCaptchaException: CAPTCHA (us-en) (suspended_time=0)
searx.exceptions.SearxEngineCaptchaException: CAPTCHA (wt-wt) (suspended_time=0)
```

## Root Cause

DuckDuckGo is the default engine in SearXNG's `use_default_settings: true` configuration. When DDG starts returning CAPTCHA challenges (which happens periodically), SearXNG returns **0 results for every query** — even though other engines (Google, Bing, Brave) may still work. The empty results propagate to all queries because DDG is the primary engine.

## Impact on Remote Job Scanning

- All SearXNG-based portal searches return 0 results
- `site:remotive.com`, `site:jobgether.com`, `site:remote.co` etc. all fail
- The web UI at `http://localhost:8888/` works but JSON API returns empty

## Workarounds Used (2026-06-29)

### 1. Remotive API (direct, no SearXNG needed)
```bash
curl -s "https://remotive.com/api/remote-jobs?search=director&limit=50"
```
Returns 34 jobs (same as RSS feed). The API ignores search parameter — always returns the same 34 most recent jobs regardless of query.

### 2. Remotive RSS Feed
```bash
curl -s "https://remotive.com/remote-jobs/feed"
```
Parse with Python's `xml.etree.ElementTree` or regex. Returns 34 items with title, company, location, category, link, pubDate.

### 3. Jobgether via Camoufox Browser
Jobgether blocks direct curl (403 Forbidden) but Camoufox browser works:
```python
browser_navigate(url='https://jobgether.com/offer/{offer_id}')
browser_console(expression='document.body.innerText')
```
The full JD is rendered in the page HTML. Works for all Jobgether offer pages.

### 4. Remotive Detail Pages (curl works)
```bash
curl -s "https://remotive.com/remote/jobs/artificial-intelligence/{slug}"
```
Full JD available in HTML under `Role Description` section. Parse with regex.

## Permanent Fix

Disable DuckDuckGo in SearXNG settings.yml:

```yaml
engines:
  - name: duckduckgo
    disabled: true
  - name: google
    disabled: false
  - name: bing
    disabled: false
  - name: brave
    disabled: false
```

Then restart: `~/searxng-native/searxng.sh restart`
