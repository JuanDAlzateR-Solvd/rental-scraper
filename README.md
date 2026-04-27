# medellin-rental-scraper

Scrapes publicly available rental apartment listings from [Ciencuadras](https://www.ciencuadras.com) for Medellín and exports them to CSV.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py --max-pages 3 --output listings.csv --verbose
```

### Flags

| Flag | Default | Description |
|------|---------|-------------|
| `--max-pages` | `5` | Maximum listing pages to fetch |
| `--output` | auto-timestamped | CSV output file path |
| `--delay-min` | `2.0` | Minimum seconds between requests |
| `--delay-max` | `5.0` | Maximum seconds between requests |
| `--verbose` | off | Print progress to stdout |

## Run tests

```bash
pytest -v
```

## Ethical constraints

- Respects `robots.txt`
- No `/search/` paths scraped
- No blocked query parameters (`?q=`, `?v=`, `?f=`, `?d=`, `?autopauta=`)
- Polite random delay between every request
- Hard page cap via `--max-pages`
- No CAPTCHA bypass, login, or paywall circumvention
