"""Entry point for medellin-rental-scraper.

Usage:
    python main.py [--max-pages N] [--output FILE] [--delay-min S] [--delay-max S] [--verbose]

TODO: Wire CLI args to scraper orchestrator once implemented.
"""

from src.rental_scraper.config import parse_args


def main() -> None:
    args = parse_args()
    # TODO: instantiate CiencuadrasScraper with args and call .run()
    print(f"[stub] Would scrape up to {args.max_pages} page(s). Output: {args.output}")


if __name__ == "__main__":
    main()
