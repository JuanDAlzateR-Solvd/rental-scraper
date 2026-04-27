"""Abstract base class for all scrapers."""

import abc
import logging
import random
import time
from typing import Iterator

import requests

from src.rental_scraper.models import RentalListing
from src.rental_scraper.utils.robots import RobotsChecker

SCRAPER_USER_AGENT = (
    "medellin-rental-scraper/0.1 (educational; github.com/jd/medellin-rental-scraper)"
)

logger = logging.getLogger(__name__)


class BaseScraper(abc.ABC):
    def __init__(
        self,
        max_pages: int,
        delay_min: float = 2.0,
        delay_max: float = 5.0,
        verbose: bool = False,
    ) -> None:
        self.max_pages = max_pages
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.verbose = verbose

        self.session = requests.Session()
        self.session.headers.update({"User-Agent": SCRAPER_USER_AGENT})
        self._robots: RobotsChecker | None = None

    # ------------------------------------------------------------------
    # Subclass contract
    # ------------------------------------------------------------------

    @property
    @abc.abstractmethod
    def base_url(self) -> str:
        """Root URL of the site being scraped."""

    @abc.abstractmethod
    def listing_page_urls(self) -> Iterator[str]:
        """Yield paginated listing-index URLs up to max_pages."""

    @abc.abstractmethod
    def parse_listings(self, html: str, page_url: str) -> list[RentalListing]:
        """Extract RentalListing objects from a listing-index HTML page."""

    # ------------------------------------------------------------------
    # Orchestration
    # ------------------------------------------------------------------

    def run(self) -> list[RentalListing]:
        """Fetch pages, enforce robots.txt, and return all parsed listings."""
        self._init_robots()
        results: list[RentalListing] = []

        for url in self.listing_page_urls():
            if self._robots and not self._robots.is_allowed(url):
                logger.warning("robots.txt disallows %s — stopping.", url)
                break

            try:
                html = self._fetch(url)
            except requests.HTTPError as exc:
                logger.error(
                    "HTTP %s fetching %s — skipping page.",
                    exc.response.status_code,
                    url,
                )
                continue
            except requests.RequestException as exc:
                logger.error("Network error fetching %s: %s — skipping page.", url, exc)
                continue

            try:
                page_listings = self.parse_listings(html, url)
            except Exception as exc:
                logger.error("Parse error on %s: %s — skipping page.", url, exc)
                continue

            if not page_listings:
                logger.warning("No listings on %s — treating as end of results.", url)
                break

            results.extend(page_listings)
            logger.info(
                "Fetched %d listings from %s (running total: %d).",
                len(page_listings),
                url,
                len(results),
            )

        return results

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------

    def _fetch(self, url: str) -> str:
        self._polite_delay()
        logger.debug("GET %s", url)
        response = self.session.get(url, timeout=15)
        response.raise_for_status()
        return response.text

    def _polite_delay(self) -> None:
        delay = random.uniform(self.delay_min, self.delay_max)
        if delay:
            logger.debug("Sleeping %.1fs …", delay)
            time.sleep(delay)

    # ------------------------------------------------------------------
    # Robots
    # ------------------------------------------------------------------

    def _init_robots(self) -> None:
        if self._robots is None:
            self._robots = RobotsChecker(self.base_url, self.session)
