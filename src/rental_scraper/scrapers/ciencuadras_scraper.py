"""Ciencuadras scraper — fetches paginated listing-index pages."""

import sys
from pathlib import Path
from typing import Iterator

from bs4 import BeautifulSoup

from src.rental_scraper.models import RentalListing
from src.rental_scraper.parsers.ciencuadras_parser import parse_ciencuadras_listings
from src.rental_scraper.scrapers.base_scraper import BaseScraper

BASE_URL = "https://www.ciencuadras.com"
# Public browse path — no /search/, no blocked query params.
LISTINGS_PATH = "/arriendo/medellin/apartamento"

_DEBUG_HTML_PATH = Path("output/debug/ciencuadras_last_response.html")


class CiencuadrasScraper(BaseScraper):
    @property
    def base_url(self) -> str:
        return BASE_URL

    def listing_page_urls(self) -> Iterator[str]:
        """Yield up to max_pages listing-index URLs.

        Page 1 uses the bare path; pages 2+ append the page number as a
        path segment (e.g. /arriendo/medellin/apartamento/2).
        """
        yield f"{BASE_URL}{LISTINGS_PATH}"
        for page in range(2, self.max_pages + 1):
            yield f"{BASE_URL}{LISTINGS_PATH}/{page}"

    def parse_listings(self, html: str, page_url: str) -> list[RentalListing]:
        listings = parse_ciencuadras_listings(html, BASE_URL)
        if not listings:
            self._print_diagnostics(html, page_url)
            self._save_debug_html(html)
        return listings

    # ------------------------------------------------------------------
    # Diagnostics — printed to stderr so they appear on the terminal
    # without interfering with the return value
    # ------------------------------------------------------------------

    def _print_diagnostics(self, html: str, page_url: str) -> None:
        soup = BeautifulSoup(html, "lxml")
        all_anchors = soup.find_all("a", href=True)
        inmueble_links = [a for a in all_anchors if "/inmueble/" in a.get("href", "")]
        apt_links = [
            a for a in all_anchors
            if "apartamento en arriendo" in a.get_text("", strip=True).lower()
        ]

        print("[DIAGNOSTIC] Parser returned 0 listings", file=sys.stderr)
        print(f"  Requested URL              : {page_url}", file=sys.stderr)
        print(f"  HTML length                : {len(html):,} chars", file=sys.stderr)
        print(f"  Contains 'resultados'      : {'resultados' in html}", file=sys.stderr)
        print(
            f"  Contains 'Adm. incluida'   : {'Administración incluida' in html}",
            file=sys.stderr,
        )
        print(f"  Total <a href> anchors     : {len(all_anchors)}", file=sys.stderr)
        print(f"  /inmueble/ links           : {len(inmueble_links)}", file=sys.stderr)
        print(
            f"  'Apartamento en arriendo' links: {len(apt_links)}", file=sys.stderr
        )

    def _save_debug_html(self, html: str) -> None:
        _DEBUG_HTML_PATH.parent.mkdir(parents=True, exist_ok=True)
        _DEBUG_HTML_PATH.write_text(html, encoding="utf-8")
        print(
            f"[DIAGNOSTIC] Saved debug HTML → {_DEBUG_HTML_PATH}", file=sys.stderr
        )
