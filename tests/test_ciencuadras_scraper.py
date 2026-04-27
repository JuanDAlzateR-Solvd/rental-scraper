"""Tests for CiencuadrasScraper — all HTTP is mocked; no live requests."""

from pathlib import Path

import requests
import responses as responses_lib

from src.rental_scraper.scrapers.ciencuadras_scraper import (
    BASE_URL,
    LISTINGS_PATH,
    CiencuadrasScraper,
)

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

ROBOTS_TXT = (Path(__file__).parent / "fixtures" / "robots.txt").read_text()
FIXTURE_HTML = (
    Path(__file__).parent / "fixtures" / "ciencuadras_medellin_apartments.html"
).read_text(encoding="utf-8")

PAGE_1_URL = f"{BASE_URL}{LISTINGS_PATH}"
PAGE_2_URL = f"{BASE_URL}{LISTINGS_PATH}/2"
ROBOTS_URL = f"{BASE_URL}/robots.txt"

# Minimal HTML that contains no article.card elements → parser returns [].
EMPTY_PAGE_HTML = "<html><body><p>No listings here.</p></body></html>"


def _scraper(max_pages: int = 1) -> CiencuadrasScraper:
    return CiencuadrasScraper(max_pages=max_pages, delay_min=0, delay_max=0)


def _add_robots(allow_arriendo: bool = True) -> None:
    body = ROBOTS_TXT if allow_arriendo else "User-agent: *\nDisallow: /arriendo/\n"
    responses_lib.add(responses_lib.GET, ROBOTS_URL, body=body, status=200)


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------


class TestSuccessfulScrape:
    @responses_lib.activate
    def test_returns_listings_from_fixture(self):
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)

        listings = _scraper(max_pages=1).run()

        assert len(listings) >= 1

    @responses_lib.activate
    def test_listings_have_required_fields(self):
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)

        listings = _scraper(max_pages=1).run()
        first = listings[0]

        assert first.source == "ciencuadras"
        assert first.title
        assert first.url.startswith("https://")
        assert first.scraped_at

    @responses_lib.activate
    def test_fetches_multiple_pages(self):
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)
        responses_lib.add(responses_lib.GET, PAGE_2_URL, body=FIXTURE_HTML, status=200)

        listings = _scraper(max_pages=2).run()

        # Two identical pages → twice the listings
        assert len(listings) >= 2

    @responses_lib.activate
    def test_respects_max_pages(self):
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)

        _scraper(max_pages=1).run()

        # Only robots.txt + page 1 should be requested
        urls_called = [call.request.url for call in responses_lib.calls]
        assert PAGE_2_URL not in urls_called


# ---------------------------------------------------------------------------
# Robots enforcement
# ---------------------------------------------------------------------------


class TestRobotsTxt:
    @responses_lib.activate
    def test_disallowed_path_stops_scraping(self):
        _add_robots(allow_arriendo=False)

        listings = _scraper(max_pages=1).run()

        assert listings == []
        # No listing page should have been fetched
        urls_called = [call.request.url for call in responses_lib.calls]
        assert PAGE_1_URL not in urls_called

    @responses_lib.activate
    def test_robots_fetch_failure_is_permissive(self):
        """If robots.txt cannot be fetched, scraping should proceed."""
        responses_lib.add(
            responses_lib.GET, ROBOTS_URL, body=requests.ConnectionError("connection refused")
        )
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)

        listings = _scraper(max_pages=1).run()

        assert len(listings) >= 1


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    @responses_lib.activate
    def test_http_error_is_skipped(self):
        """A 503 on a page is logged and skipped; run() returns [] not raises."""
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, status=503)

        listings = _scraper(max_pages=1).run()

        assert listings == []

    @responses_lib.activate
    def test_network_error_is_skipped(self):
        """A connection error on a page is logged and skipped."""
        _add_robots()
        responses_lib.add(
            responses_lib.GET, PAGE_1_URL, body=requests.ConnectionError("connection timed out")
        )

        listings = _scraper(max_pages=1).run()

        assert listings == []

    @responses_lib.activate
    def test_empty_page_stops_pagination(self):
        """A page with no listings signals end-of-results; subsequent pages are not fetched."""
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)
        responses_lib.add(responses_lib.GET, PAGE_2_URL, body=EMPTY_PAGE_HTML, status=200)

        _scraper(max_pages=3).run()

        urls_called = [call.request.url for call in responses_lib.calls]
        # Page 3 must not be fetched after page 2 returned nothing
        assert f"{BASE_URL}{LISTINGS_PATH}/3" not in urls_called

    @responses_lib.activate
    def test_http_error_on_later_page_does_not_drop_earlier_results(self):
        """Listings already collected from successful pages are preserved."""
        _add_robots()
        responses_lib.add(responses_lib.GET, PAGE_1_URL, body=FIXTURE_HTML, status=200)
        responses_lib.add(responses_lib.GET, PAGE_2_URL, status=404)

        listings = _scraper(max_pages=2).run()

        assert len(listings) >= 1
