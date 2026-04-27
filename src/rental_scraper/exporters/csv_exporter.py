"""Writes listing objects to CSV files."""

import csv
import logging
from pathlib import Path

from src.rental_scraper.models import Listing, RentalListing

logger = logging.getLogger(__name__)

FIELDS = ["url", "title", "price_cop", "neighbourhood", "area_m2", "bedrooms", "bathrooms", "scraped_at"]

RENTAL_LISTING_FIELDS = [
    "source", "title", "price_cop", "location", "neighborhood", "city",
    "property_type", "area_m2", "bedrooms", "bathrooms", "parking_spaces",
    "url", "scraped_at",
]


def export(listings: list[Listing], output_path: str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for listing in listings:
            writer.writerow(listing.to_dict())
    logger.info("Wrote %d listings to %s", len(listings), path)
    return path


def export_listings_to_csv(listings: list[RentalListing], output_path: str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=RENTAL_LISTING_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for listing in listings:
            writer.writerow(listing.to_dict())
    logger.info("Wrote %d listings to %s", len(listings), path)
    return path
