"""Tests for CiencuadrasParser and parse_ciencuadras_listings — no live requests."""

from pathlib import Path

import pytest

from src.rental_scraper.parsers.ciencuadras_parser import (
    CiencuadrasParser,
    parse_ciencuadras_listings,
)

BASE_URL = "https://www.ciencuadras.com"

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FIXTURE_HTML = (Path(__file__).parent / "fixtures" / "listing_page.html").read_text(
    encoding="utf-8"
)
PAGE_URL = f"{BASE_URL}/arriendo/apartamento/medellin"

_REAL_FIXTURE_HTML = (
    Path(__file__).parent / "fixtures" / "ciencuadras_medellin_apartments.html"
).read_text(encoding="utf-8")

# Minimal HTML with <a href="/inmueble/..."> anchors, matching Ciencuadras card format.
# - Listing 1001: full data (price, area, specs, location)
# - Listing 1001 (duplicate): same URL → should be deduplicated
# - Listing 1002: partial (title only, no numeric fields)
_ANCHOR_HTML = """\
<html><body>
  <div class="card">
    <a href="/inmueble/apartamento-en-arriendo-en-poblado-medellin-1001">
      Administración incluida: $3,500,000 Apartamento en arriendo
      medellín, el poblado 75.0 m2 Habit. 2 Baños 1 Garaje 1
    </a>
  </div>
  <div class="card">
    <a href="/inmueble/apartamento-en-arriendo-en-poblado-medellin-1001">imagen</a>
  </div>
  <div class="card">
    <a href="/inmueble/apartamento-en-arriendo-en-laureles-medellin-1002">
      Apartamento en arriendo
    </a>
  </div>
</body></html>
"""


# ---------------------------------------------------------------------------
# Legacy CiencuadrasParser class tests (listing_page.html fixture)
# ---------------------------------------------------------------------------

@pytest.fixture
def parser():
    return CiencuadrasParser(base_url=BASE_URL)


@pytest.fixture
def listings(parser):
    return parser.parse(FIXTURE_HTML, PAGE_URL)


class TestParse:
    def test_skips_card_without_link(self, listings):
        # 4 cards in fixture, 1 has no link → 3 listings
        assert len(listings) == 3

    def test_first_listing_url_is_absolute(self, listings):
        assert listings[0].url.startswith("https://")

    def test_first_listing_title(self, listings):
        assert listings[0].title == "Apartamento en arriendo en El Poblado"

    def test_first_listing_price(self, listings):
        assert listings[0].price_cop == 2500000

    def test_first_listing_neighbourhood(self, listings):
        assert listings[0].neighbourhood == "El Poblado, Medellín"

    def test_first_listing_area(self, listings):
        assert listings[0].area_m2 == 75.0

    def test_first_listing_bedrooms(self, listings):
        assert listings[0].bedrooms == 3

    def test_first_listing_bathrooms(self, listings):
        assert listings[0].bathrooms == 2

    def test_incomplete_card_has_none_fields(self, listings):
        incomplete = listings[2]
        assert incomplete.price_cop is None
        assert incomplete.area_m2 is None
        assert incomplete.bedrooms is None

    def test_scraped_at_is_set(self, listings):
        assert listings[0].scraped_at is not None


# ---------------------------------------------------------------------------
# parse_ciencuadras_listings() — anchor-based parsing (inline fixture)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def anchor_listings():
    return parse_ciencuadras_listings(_ANCHOR_HTML, BASE_URL)


class TestAnchorBasedParsing:
    def test_returns_listings(self, anchor_listings):
        assert len(anchor_listings) >= 1

    def test_duplicate_urls_removed(self, anchor_listings):
        # 3 anchors, 2 unique URLs → exactly 2 listings
        assert len(anchor_listings) == 2

    def test_all_listings_have_url(self, anchor_listings):
        assert all(l.url for l in anchor_listings)

    def test_all_listings_have_title(self, anchor_listings):
        assert all(l.title for l in anchor_listings)

    def test_urls_are_absolute(self, anchor_listings):
        assert all(l.url.startswith("https://") for l in anchor_listings)

    def test_source_is_ciencuadras(self, anchor_listings):
        assert all(l.source == "ciencuadras" for l in anchor_listings)

    def test_first_listing_price(self, anchor_listings):
        assert anchor_listings[0].price_cop == 3500000

    def test_first_listing_area(self, anchor_listings):
        assert anchor_listings[0].area_m2 == 75.0

    def test_first_listing_bedrooms(self, anchor_listings):
        assert anchor_listings[0].bedrooms == 2

    def test_first_listing_bathrooms(self, anchor_listings):
        assert anchor_listings[0].bathrooms == 1

    def test_first_listing_parking(self, anchor_listings):
        assert anchor_listings[0].parking_spaces == 1

    def test_partial_listing_is_kept(self, anchor_listings):
        """A listing with only a URL+title is kept; missing fields are None."""
        partial = anchor_listings[1]
        assert partial.url
        assert partial.title
        assert partial.price_cop is None
        assert partial.area_m2 is None
        assert partial.bedrooms is None
        assert partial.bathrooms is None


# ---------------------------------------------------------------------------
# parse_ciencuadras_listings() — real saved fixture
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def real_listings():
    return parse_ciencuadras_listings(_REAL_FIXTURE_HTML, BASE_URL)


class TestParseCiencuadrasListings:
    def test_returns_at_least_one_listing(self, real_listings):
        assert len(real_listings) >= 1

    def test_all_listings_have_url(self, real_listings):
        assert all(l.url for l in real_listings)

    def test_all_listings_have_title(self, real_listings):
        assert all(l.title for l in real_listings)

    def test_first_listing_url_is_absolute(self, real_listings):
        assert real_listings[0].url.startswith("https://")

    def test_first_listing_url_contains_inmueble(self, real_listings):
        assert "/inmueble/" in real_listings[0].url

    def test_no_duplicate_urls(self, real_listings):
        urls = [l.url for l in real_listings]
        assert len(urls) == len(set(urls))

    def test_source_is_ciencuadras(self, real_listings):
        assert all(l.source == "ciencuadras" for l in real_listings)

    def test_scraped_at_is_set(self, real_listings):
        assert real_listings[0].scraped_at is not None

    def test_some_listings_have_price_cop(self, real_listings):
        assert any(l.price_cop is not None for l in real_listings)

    def test_some_listings_have_area_m2(self, real_listings):
        assert any(l.area_m2 is not None for l in real_listings)

    def test_some_listings_have_bedrooms(self, real_listings):
        assert any(l.bedrooms is not None for l in real_listings)

    def test_some_listings_have_bathrooms(self, real_listings):
        assert any(l.bathrooms is not None for l in real_listings)

    def test_first_listing_numeric_fields(self, real_listings):
        # Spot-check against known values in the saved fixture
        first = real_listings[0]
        assert first.price_cop == 5200000
        assert first.area_m2 == 95.0
        assert first.bedrooms == 3
        assert first.bathrooms == 2
        assert first.parking_spaces == 1
        assert first.property_type == "Apartamento"

    def test_first_listing_location(self, real_listings):
        first = real_listings[0]
        assert first.city == "Medellín"
        assert first.neighborhood == "Castropol"
