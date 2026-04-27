"""BeautifulSoup parser for Ciencuadras listing-index pages."""

import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from src.rental_scraper.models import Listing, RentalListing
from src.rental_scraper.utils.text_cleaning import (
    extract_bathrooms,
    extract_bedrooms,
    extract_parking_spaces,
    normalize_whitespace,
    parse_area_to_float,
    parse_cop,
    parse_float,
    parse_int,
    parse_price_to_int,
)

# Maps JSON-LD @type values to Spanish property-type labels
_JSONLD_TYPE_MAP: dict[str, str] = {
    "Apartment": "Apartamento",
    "House": "Casa",
    "SingleFamilyResidence": "Casa",
}

# Class-name fragments that indicate a listing card container element
_CARD_CLASS_KEYWORDS = ("card", "item", "result", "listing", "property", "carousel")


def parse_ciencuadras_listings(html: str, base_url: str) -> list[RentalListing]:
    """Parse a Ciencuadras listing-index page and return structured listings.

    Strategy 1 (primary): find every <a href="/inmueble/..."> link and extract
    fields from the anchor text / surrounding card container. Works for any
    server-rendered HTML regardless of CSS class names.

    Strategy 2 (fallback): extract from JSON-LD ItemList + article.card elements.
    Retained for Angular SSR pages where JS injected structured data but routing
    links are not rendered as real <a href> tags.
    """
    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    listings: list[RentalListing] = []

    # Strategy 1 — anchor-based
    for a in soup.find_all("a", href=True):
        if "/inmueble/" not in a["href"]:
            continue
        listing = _extract_from_anchor(a, base_url)
        if listing and listing.url not in seen:
            seen.add(listing.url)
            listings.append(listing)

    # Strategy 2 — JSON-LD + article.card (fallback only)
    if not listings:
        jsonld_by_id = _build_jsonld_index(soup)
        for card in soup.find_all("article", class_="card"):
            prop_id = _card_property_id(card)
            if prop_id is None:
                continue
            meta = jsonld_by_id.get(prop_id, {})
            listing = _parse_card(card, meta, base_url)
            if listing and listing.url not in seen:
                seen.add(listing.url)
                listings.append(listing)

    return listings


# ---------------------------------------------------------------------------
# Anchor-based extraction (Strategy 1)
# ---------------------------------------------------------------------------

def _extract_from_anchor(a, base_url: str) -> RentalListing | None:
    """Build a RentalListing from a single <a href="/inmueble/..."> element."""
    url = urljoin(base_url, a["href"])

    # Prefer anchor text as title; fall back to a title derived from the URL slug
    anchor_text = normalize_whitespace(a.get_text())
    title = anchor_text or _title_from_url(url)
    if not title:
        return None

    container = _card_container_text(a)

    price_cop = parse_price_to_int(container) if "$" in (container or "") else None
    area_m2 = _parse_area_from_text(container)
    bedrooms = extract_bedrooms(container or "")
    bathrooms = extract_bathrooms(container or "")
    parking = extract_parking_spaces(container or "")
    location = _parse_location_from_text(container)
    city, neighborhood = _split_location(location)

    return RentalListing(
        source="ciencuadras",
        title=title,
        url=url,
        price_cop=price_cop,
        area_m2=area_m2,
        bedrooms=bedrooms,
        bathrooms=bathrooms,
        parking_spaces=parking,
        location=location,
        city=city,
        neighborhood=neighborhood,
        property_type=_infer_type_from_url(url),
    )


def _card_container_text(a) -> str:
    """Return the text of the nearest ancestor that looks like a listing card.

    Walks up at most 8 levels; stops at article/li elements or elements whose
    class name contains a card-like keyword.  Falls back to the anchor's own text.
    """
    node = a.parent
    for _ in range(8):
        if node is None or node.name in ("body", "html"):
            break
        if node.name in ("article", "li", "section"):
            return node.get_text(" ", strip=True)
        classes = " ".join(node.get("class", []))
        if any(kw in classes for kw in _CARD_CLASS_KEYWORDS):
            return node.get_text(" ", strip=True)
        node = node.parent
    return a.get_text(" ", strip=True)


def _parse_area_from_text(text: str | None) -> float | None:
    """Extract area value from text containing a pattern like '95.0 m2' or '63,5 m²'."""
    if not text:
        return None
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*m[2²]", text, re.IGNORECASE)
    if not m:
        return None
    return float(m.group(1).replace(",", "."))


def _parse_location_from_text(text: str | None) -> str | None:
    """Extract a 'city, zone, neighborhood' location string from container text.

    Looks for the substring between 'arriendo' / 'venta' and the area pattern.
    """
    if not text:
        return None
    m = re.search(
        r"(?:arriendo|venta)\s+([a-záéíóúüñ][^$\d]+?)\s+\d+(?:[.,]\d+)?\s*m[2²]",
        text,
        re.IGNORECASE,
    )
    if m:
        return normalize_whitespace(m.group(1))
    return None


def _title_from_url(url: str) -> str | None:
    """Derive a human-readable title from a /inmueble/ URL slug."""
    if "/inmueble/" not in url:
        return None
    slug = url.split("/inmueble/")[-1].rstrip("/")
    slug = re.sub(r"-\d+$", "", slug)  # strip trailing property ID
    return slug.replace("-", " ").title() if slug else None


# ---------------------------------------------------------------------------
# JSON-LD + article.card extraction (Strategy 2 fallback)
# ---------------------------------------------------------------------------

def _build_jsonld_index(soup) -> dict[str, dict]:
    """Return a dict mapping property ID → raw JSON-LD ListItem dict."""
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except (json.JSONDecodeError, AttributeError):
            continue
        if data.get("@type") == "ItemList":
            index: dict[str, dict] = {}
            for item in data.get("itemListElement", []):
                url = item.get("url", "")
                m = re.search(r"-(\d+)$", url)
                if m:
                    index[m.group(1)] = item
            return index
    return {}


def _card_property_id(card) -> str | None:
    """Extract the numeric property ID from data-qa-id, e.g. 'cc-rs-rs-card_property_3674003'."""
    qa = card.get("data-qa-id", "")
    m = re.search(r"_(\d+)$", qa)
    return m.group(1) if m else None


def _parse_card(card, meta: dict, base_url: str) -> RentalListing | None:
    prop_id = _card_property_id(card)

    item = meta.get("item", {})
    url = item.get("url") or meta.get("url") or ""
    if not url and base_url and prop_id:
        url = f"{base_url.rstrip('/')}/inmueble/{prop_id}"
    if not url:
        return None

    title_el = card.find("h3")
    title = (
        normalize_whitespace(item.get("name"))
        or normalize_whitespace(title_el.get_text() if title_el else None)
    )
    if not title:
        return None

    offers = item.get("offers", {})
    price_raw = offers.get("price", "")
    price_cop: int | None = int(price_raw) if str(price_raw).isdigit() else None
    if price_cop is None:
        price_el = card.find(class_="card__price-big")
        price_cop = parse_price_to_int(price_el.get_text(strip=True) if price_el else None)

    item_offered = offers.get("itemOffered", {})
    area_raw = item_offered.get("floorSize", {}).get("value")
    area_m2 = parse_area_to_float(str(area_raw)) if area_raw is not None else None

    baths_raw = item_offered.get("numberOfBathroomsTotal", "")
    bathrooms: int | None = int(baths_raw) if str(baths_raw).isdigit() else None

    loc_el = card.find(class_="card__direction")
    location = normalize_whitespace(loc_el.get_text() if loc_el else None)
    city, neighborhood = _split_location(location)

    specs_el = card.find(class_="specs")
    specs_text = specs_el.get_text(" ", strip=True) if specs_el else ""
    bedrooms = extract_bedrooms(specs_text)
    parking = extract_parking_spaces(specs_text)
    if bathrooms is None:
        bathrooms = extract_bathrooms(specs_text)

    offered_type = item_offered.get("@type", "")
    property_type = _JSONLD_TYPE_MAP.get(offered_type) or _infer_type_from_url(url)

    return RentalListing(
        source="ciencuadras",
        title=title,
        url=url,
        price_cop=price_cop,
        location=location,
        neighborhood=neighborhood,
        city=city,
        property_type=property_type,
        area_m2=area_m2,
        bedrooms=bedrooms,
        bathrooms=bathrooms,
        parking_spaces=parking,
    )


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _split_location(text: str | None) -> tuple[str | None, str | None]:
    """Split 'city, zone, neighborhood' into (city, neighborhood)."""
    if not text:
        return None, None
    parts = [p.strip() for p in text.split(",")]
    city = parts[0].title() if parts else None
    neighborhood = parts[-1].title() if len(parts) >= 2 else None
    return city, neighborhood


def _infer_type_from_url(url: str) -> str | None:
    if "apartamento" in url:
        return "Apartamento"
    if "casa" in url:
        return "Casa"
    return None


# ---------------------------------------------------------------------------
# Legacy class — kept for backward compatibility with existing tests
# ---------------------------------------------------------------------------

class CiencuadrasParser:
    CARD_SELECTOR = "div.property-card"
    TITLE_SELECTOR = "h2.property-title"
    PRICE_SELECTOR = "span.property-price"
    NEIGHBOURHOOD_SELECTOR = "span.property-location"
    AREA_SELECTOR = "span.property-area"
    BEDROOMS_SELECTOR = "span.property-rooms"
    BATHROOMS_SELECTOR = "span.property-bathrooms"
    LINK_SELECTOR = "a.property-link"

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def parse(self, html: str, page_url: str) -> list[Listing]:
        soup = BeautifulSoup(html, "lxml")
        cards = soup.select(self.CARD_SELECTOR)
        listings: list[Listing] = []
        for card in cards:
            listing = self._parse_card(card)
            if listing:
                listings.append(listing)
        return listings

    def _parse_card(self, card) -> Listing | None:
        href = self._text(card, self.LINK_SELECTOR, attr="href")
        if not href:
            return None
        url = href if href.startswith("http") else f"{self.base_url}{href}"
        return Listing(
            url=url,
            title=self._text(card, self.TITLE_SELECTOR),
            price_cop=parse_cop(self._text(card, self.PRICE_SELECTOR)),
            neighbourhood=self._text(card, self.NEIGHBOURHOOD_SELECTOR),
            area_m2=parse_float(self._text(card, self.AREA_SELECTOR)),
            bedrooms=parse_int(self._text(card, self.BEDROOMS_SELECTOR)),
            bathrooms=parse_int(self._text(card, self.BATHROOMS_SELECTOR)),
        )

    @staticmethod
    def _text(tag, selector: str, attr: str | None = None) -> str | None:
        el = tag.select_one(selector)
        if el is None:
            return None
        if attr:
            return el.get(attr)
        return el.get_text(strip=True) or None
