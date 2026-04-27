"""CLI argument parsing and scraper configuration."""

import argparse
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ScraperConfig:
    max_pages: int = 5
    output: str = field(default_factory=lambda: f"listings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    delay_min: float = 2.0
    delay_max: float = 5.0
    verbose: bool = False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape rental listings from Ciencuadras for Medellín."
    )
    parser.add_argument(
        "--max-pages", type=int, default=5,
        help="Maximum number of listing pages to scrape (default: 5).",
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="CSV output file path. Defaults to listings_YYYYMMDD_HHMMSS.csv.",
    )
    parser.add_argument(
        "--delay-min", type=float, default=2.0,
        help="Minimum seconds to wait between requests (default: 2.0).",
    )
    parser.add_argument(
        "--delay-max", type=float, default=5.0,
        help="Maximum seconds to wait between requests (default: 5.0).",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Print progress information to stdout.",
    )
    return parser.parse_args()


def config_from_args(args: argparse.Namespace) -> ScraperConfig:
    # TODO: call this in main.py once scraper is wired up
    return ScraperConfig(
        max_pages=args.max_pages,
        output=args.output or f"listings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        delay_min=args.delay_min,
        delay_max=args.delay_max,
        verbose=args.verbose,
    )
