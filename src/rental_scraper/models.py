"""Data models for rental listings."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Listing:
    url: str
    title: Optional[str] = None
    price_cop: Optional[int] = None
    neighbourhood: Optional[str] = None
    area_m2: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    scraped_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "price_cop": self.price_cop,
            "neighbourhood": self.neighbourhood,
            "area_m2": self.area_m2,
            "bedrooms": self.bedrooms,
            "bathrooms": self.bathrooms,
            "scraped_at": self.scraped_at,
        }


@dataclass
class RentalListing:
    source: str
    title: str
    url: str
    scraped_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    price_cop: Optional[int] = None
    location: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    property_type: Optional[str] = None
    area_m2: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    parking_spaces: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "title": self.title,
            "price_cop": self.price_cop,
            "location": self.location,
            "neighborhood": self.neighborhood,
            "city": self.city,
            "property_type": self.property_type,
            "area_m2": self.area_m2,
            "bedrooms": self.bedrooms,
            "bathrooms": self.bathrooms,
            "parking_spaces": self.parking_spaces,
            "url": self.url,
            "scraped_at": self.scraped_at,
        }
