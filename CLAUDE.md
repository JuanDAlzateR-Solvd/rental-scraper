# CLAUDE.md — Persistent instructions for Claude Code sessions

## 1. Project Overview

Python CLI scraper for publicly available rental listings from Ciencuadras.
- Target: Medellín and nearby areas.
- Output: timestamped CSV files via the `csv` stdlib module.
- Entry point: `python -m rental_scraper` (or the manual command in §5).

## 2. Tech Stack

| Layer | Choice |
|-------|--------|
| HTTP | `requests` |
| Parsing | `BeautifulSoup4` + `lxml` |
| Testing | `pytest` + `responses` (offline mocks) |
| Output | `csv` (stdlib) |
| CLI | `argparse` (stdlib) |

Do **not** add Playwright, Selenium, pandas, a database, or a frontend unless
explicitly requested.

## 3. Ethical Scraping Rules

- Fetch and honour `robots.txt` before every crawl session.
- Never scrape `/search/` paths.
- Never use blocked query params: `?q=`, `?v=`, `?f=`, `?d=`, `?autopauta=`.
- Never bypass CAPTCHA, login walls, paywalls, or anti-bot mechanisms.
- Insert a random 2–5 s delay between requests (`delay_min` / `delay_max`).
- Keep `--max-pages` small (default 5) during development.
- Send a descriptive, honest `User-Agent` string.

## 4. Architecture Rules

```
src/rental_scraper/
├── scrapers/        # HTTP only — no parsing logic
├── parsers/         # HTML → list[RentalListing] — no HTTP
├── exporters/       # list[RentalListing] → CSV — no HTTP/parsing
└── utils/           # text_cleaning, robots, filtering — pure functions
```

- Keep scraping, parsing, cleaning, filtering, and exporting **separated**.
- `main.py` is an entry point only — no business logic there.
- Parser tests **must** use local HTML fixtures (`tests/fixtures/`).
- Tests must **not** make live network requests.
- The active model is `RentalListing` (in `models.py`); `Listing` is legacy.

## 5. Testing Commands

```bash
# Run full suite after any code change
pytest

# Manual scraper validation (respects robots.txt + polite delay)
python -c "
from src.rental_scraper.scrapers.ciencuadras_scraper import CiencuadrasScraper
listings = CiencuadrasScraper(max_pages=1).run()
print(len(listings))
print(listings[:3])
"

# Refresh the saved fixture when the live page structure changes
curl -L "https://www.ciencuadras.com/arriendo/medellin/apartamento" \
     -o tests/fixtures/ciencuadras_medellin_apartments.html
```

## 6. Session Workflow

1. Read `PROJECT_CONTEXT.md` at the start of each session.
2. Inspect relevant files before editing — never guess at current contents.
3. Make minimal, targeted changes; do not opportunistically refactor.
4. Run `pytest` after every change.
5. End each session with: files changed, validation result, next recommended step.

## 7. Token Optimisation

- Read only the files relevant to the current task.
- Do not rewrite working files without a clear reason.
- Do not introduce new dependencies without asking first.
- Parser logic lives in `parsers/`; do not duplicate it in `scrapers/`.
- If a file is large and you only need part of it, use `offset` + `limit`.
