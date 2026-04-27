# medellin-rental-scraper — Project Context

## Project Goal

Scrape publicly available rental apartment listings from Ciencuadras for Medellín,
Colombia, and export structured data to CSV for analysis or personal use.

---

## Tech Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3.11+ | Broad ecosystem, fast iteration |
| HTTP | `requests` | Simple, synchronous, sufficient for static pages |
| Parsing | `BeautifulSoup4` (lxml) | Lightweight HTML parsing |
| CLI | `argparse` (stdlib) | No extra dependency for MVP |
| Output | `csv` (stdlib) | Portable, zero dependencies |
| Testing | `pytest` + `responses` | Offline fixture-based tests |
| Config | Environment variables / CLI flags | No config file needed at MVP scale |

Playwright is explicitly out of scope unless `requests` + `BeautifulSoup` proves
insufficient (e.g., JS-rendered listings with no static fallback).

---

## Ethical Scraping Constraints

1. **robots.txt** — Fetch and honour `robots.txt` before any crawl session starts.
   Abort if the target path is disallowed.
4. **No circumvention** — Do not bypass CAPTCHA, login walls, paywalls, or
   any anti-bot mechanism. If a 403/429/CAPTCHA is received, stop and surface
   the error to the user.
5. **Polite delays** — Insert a random delay of 2–5 seconds between every request
   (configurable via `--delay-min` / `--delay-max`).
6. **Page cap** — Always enforce `--max-pages` (default: 5) so a misconfigured
   run cannot hammer the server.
7. **User-Agent** — Send a descriptive, honest User-Agent string (e.g.,
   `medellin-rental-scraper/0.1 (educational; contact: <email>)`).
8. **Public data only** — Only collect data visible to an unauthenticated visitor
   without any interaction beyond normal page loads.

---

## MVP Scope

- Discover listing URLs from category/browse pages (not `/search/`).
- Extract per-listing fields:
  - Title
  - Price (COP)
  - Neighbourhood / zone
  - Size (m²)
  - Bedrooms
  - Bathrooms
  - URL
  - Scraped timestamp
- Write results to a timestamped CSV file (`listings_YYYYMMDD_HHMMSS.csv`).
- CLI entry point: `python -m medellin_rental_scraper` (or `scraper` if installed).
- Flags: `--max-pages`, `--output`, `--delay-min`, `--delay-max`, `--verbose`.
- Graceful error handling: network errors, missing fields (use `None`), robots.txt
  blocks, and HTTP 4xx/5xx all surface clear messages and exit cleanly.

---

## Out of Scope (MVP)

- Playwright / browser automation
- Async / concurrent fetching
- Database storage (SQLite, Postgres, etc.)
- Price-history tracking or deduplication across runs
- Notifications or scheduling
- Proxy rotation or IP management
- Any site other than Ciencuadras
- Docker / deployment packaging
- Dashboard or visualisation

---

## Suggested Architecture

```
medellin_rental_scraper/
├── __main__.py          # Entry point, wires CLI → orchestrator
├── cli.py               # argparse definitions, returns parsed Namespace
├── robots.py            # Fetch + cache robots.txt, expose is_allowed(url)
├── fetcher.py           # requests.Session wrapper; enforces delay, User-Agent
├── parser.py            # BeautifulSoup extraction; returns List[dict]
├── exporter.py          # Writes List[dict] → CSV
└── scraper.py           # Orchestrator: robots check → paginate → parse → export

tests/
├── fixtures/            # Saved HTML snippets (no live requests)
│   ├── listing_page.html
│   └── robots.txt
├── test_parser.py
├── test_robots.py
├── test_fetcher.py
└── test_exporter.py
```

**Data flow:**
```
cli.py → scraper.py → robots.py (guard)
                    → fetcher.py (HTTP)
                    → parser.py (HTML → dicts)
                    → exporter.py (dicts → CSV)
```

Each module has one responsibility and is independently testable.

---

## Testing Strategy

- **No live network calls in tests.** Use saved HTML fixtures in `tests/fixtures/`
  and the `responses` library to mock HTTP responses.
- `test_parser.py` — Feed fixture HTML into parser functions; assert field extraction.
- `test_robots.py` — Mock robots.txt content; assert `is_allowed()` returns correct
  bool for allowed and blocked paths.
- `test_fetcher.py` — Mock HTTP responses; assert delay logic, User-Agent header,
  error propagation.
- `test_exporter.py` — Write to a `tmp_path` fixture; assert CSV rows match input.
- Aim for ~80% line coverage on business logic; skip CLI glue code.

Run with: `pytest -v`

---

## Token Optimization Rules for Future Claude Code Sessions

These rules exist to keep Claude Code sessions efficient and avoid redundant work.

1. **Read before edit.** Always read a file before editing it. Never guess at
   current contents.
2. **Grep before create.** Before creating a new module, grep for existing code
   that may already cover the need.
3. **One concern per file.** Do not combine parsing logic with HTTP logic, etc.
   Follow the architecture above.
4. **Fixtures are authoritative for tests.** Never replace fixture-based tests
   with live-network tests.
5. **Minimal diff.** Only change lines required by the task. No opportunistic
   refactors in the same commit.
6. **No speculative features.** If it is not in MVP scope, do not implement it
   without explicit user instruction.
7. **Preserve constraints.** The ethical scraping constraints (robots.txt, blocked
   paths, blocked query params, no CAPTCHA bypass) are non-negotiable and must
   be enforced in code, not just comments.
8. **CLI flags before hardcoding.** Anything a user might want to tune goes
   through a CLI flag, not a constant buried in a module.
9. **surfaces errors, never swallows them.** All HTTP/parse errors must be logged
   and propagate to a non-zero exit code.
10. **PROJECT_CONTEXT.md is the source of truth.** Update it when scope changes;
    do not let it drift from the implementation.
