"""Tests for csv_exporter — writes to tmp_path, no live requests."""

import csv
from pathlib import Path

import pytest

from src.rental_scraper.exporters.csv_exporter import RENTAL_LISTING_FIELDS, export_listings_to_csv
from src.rental_scraper.models import RentalListing


@pytest.fixture
def sample_listings():
    return [
        RentalListing(
            source="ciencuadras",
            title="Apto El Poblado",
            url="https://www.ciencuadras.com/propiedad/123",
            scraped_at="2026-01-01T00:00:00",
            price_cop=2500000,
            location="El Poblado, Medellín",
            neighborhood="El Poblado",
            city="Medellín",
            property_type="apartamento",
            area_m2=75.0,
            bedrooms=3,
            bathrooms=2,
            parking_spaces=1,
        ),
        RentalListing(
            source="ciencuadras",
            title="Apto Laureles",
            url="https://www.ciencuadras.com/propiedad/456",
            scraped_at="2026-01-01T00:00:01",
            price_cop=1800000,
            location="Laureles, Medellín",
            neighborhood="Laureles",
            city="Medellín",
            property_type="apartamento",
            area_m2=60.0,
            bedrooms=2,
            bathrooms=1,
            parking_spaces=None,
        ),
    ]


class TestExportListingsToCsv:
    def test_creates_file(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        result = export_listings_to_csv(sample_listings, str(out))
        assert result == out
        assert out.exists()

    def test_returns_path(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        result = export_listings_to_csv(sample_listings, str(out))
        assert isinstance(result, Path)

    def test_header_row(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        export_listings_to_csv(sample_listings, str(out))
        with out.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == RENTAL_LISTING_FIELDS

    def test_row_count(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        export_listings_to_csv(sample_listings, str(out))
        with out.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 2

    def test_row_values(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        export_listings_to_csv(sample_listings, str(out))
        with out.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert rows[0]["source"] == "ciencuadras"
        assert rows[0]["title"] == "Apto El Poblado"
        assert rows[0]["price_cop"] == "2500000"
        assert rows[0]["neighborhood"] == "El Poblado"
        assert rows[0]["city"] == "Medellín"
        assert rows[0]["property_type"] == "apartamento"
        assert rows[0]["area_m2"] == "75.0"
        assert rows[0]["bedrooms"] == "3"
        assert rows[0]["bathrooms"] == "2"
        assert rows[0]["parking_spaces"] == "1"
        assert rows[0]["url"] == "https://www.ciencuadras.com/propiedad/123"
        assert rows[1]["neighborhood"] == "Laureles"

    def test_none_fields_written_as_empty(self, tmp_path, sample_listings):
        out = tmp_path / "listings.csv"
        export_listings_to_csv(sample_listings, str(out))
        with out.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert rows[1]["parking_spaces"] == ""

    def test_empty_listings(self, tmp_path):
        out = tmp_path / "empty.csv"
        export_listings_to_csv([], str(out))
        assert out.exists()
        with out.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert rows == []

    def test_empty_listings_still_writes_header(self, tmp_path):
        out = tmp_path / "empty.csv"
        export_listings_to_csv([], str(out))
        with out.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == RENTAL_LISTING_FIELDS

    def test_creates_parent_directory(self, tmp_path, sample_listings):
        out = tmp_path / "subdir" / "nested" / "listings.csv"
        export_listings_to_csv(sample_listings, str(out))
        assert out.exists()
