# SearXNG Setup and Usage for Remote Job Scanning

## SearXNG Instance
- **URL**: `http://localhost:8888`
- **Health check**: `curl http://localhost:8888/health` — returns HTML page (not JSON)
- **Search API**: `curl "http://localhost:8888/search?q={query}&format=json"` — returns JSON with results array

## Configuration Notes
- SearXNG runs **natively from a venv** (NOT Docker, as of 2026-09-26). Manage it with `~/searxng-native/searxng.sh start|stop|restart|status|logs`. Live config: `~/searxng-native/config/settings.yml`
- No authentication required for local instance
- Proxies requests through meta-search aggregator, bypassing Cloudflare and SPA issues
- **Critical**: Use `provider: "searxng"` in `web_search_plus` tool calls

## API Response Format
```json
{
  "query": "search terms",
  "number_of_results": N,
  "results": [
    {
      "url": "https://...",
      "title": "Job Title",
      "content": "Snippet/description text",
      "thumbnail": null,
      "engine": "google|bing|duckduckgo|...",
      "template": "default.html",
      "parsed_url": ["https", "domain.com", "/path", "", "", ""],
      "img_src": "",
      "priority": "",
      "engines": ["engine_name"]
    }
  ]
}
```

## Usage Pattern for Job Search
```python
# In execute_code or via web_search_plus tool
web_search_plus(
    query='site:remotive.com remote "director" OR "head" OR "VP" "AI" OR "digital transformation" OR "telecom"',
    count=10,
    provider="searxng"
)
```

## Rate Limits
- No hard limits observed in testing
- Batch requests with small delays (1-2s) between different portal queries
- Rotate portals to distribute load

## Integration with web_search_plus
The `web_search_plus` tool accepts `provider: "searxng"` parameter which routes the query to the local SearXNG instance. This is the primary method for scanning remote job portals.