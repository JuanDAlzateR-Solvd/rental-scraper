"""Utility functions for cleaning and parsing text scraped from HTML."""

import re
from typing import Optional


def parse_cop(text: Optional[str]) -> Optional[int]:
    """Parse a Colombian Peso string like '$ 2.500.000' into an integer."""
    # TODO: extend to handle strings like '2.5 millones' if encountered
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def parse_float(text: Optional[str]) -> Optional[float]:
    """Extract the first float-like number from a string like '75 m²'."""
    if not text:
        return None
    match = re.search(r"[\d]+(?:[.,]\d+)?", text)
    if not match:
        return None
    return float(match.group().replace(",", "."))


def parse_int(text: Optional[str]) -> Optional[int]:
    """Extract the first integer from a string like '3 hab.' or '2 baños'."""
    if not text:
        return None
    match = re.search(r"\d+", text)
    return int(match.group()) if match else None


def clean_whitespace(text: Optional[str]) -> Optional[str]:
    """Collapse internal whitespace and strip leading/trailing space."""
    if not text:
        return None
    return re.sub(r"\s+", " ", text).strip() or None


# ---------------------------------------------------------------------------
# New helpers for RentalListing parsing
# ---------------------------------------------------------------------------

def normalize_whitespace(text: str | None) -> str | None:
    """Collapse runs of whitespace and strip; return None for blank input."""
    if not text:
        return None
    return re.sub(r"\s+", " ", text).strip() or None


def parse_price_to_int(text: str | None) -> int | None:
    """Extract a COP price from text like 'Administración incluida: $5,200,000'.

    Looks for a '$' sign and collects all digits that follow it (ignoring
    thousands separators).  Falls back to the first multi-digit number in
    the string when no '$' is present.
    """
    if not text:
        return None
    match = re.search(r"\$\s*([\d][\d.,]*)", text)
    if match:
        digits = re.sub(r"[^\d]", "", match.group(1))
        return int(digits) if digits else None
    # Fallback for bare numbers like '2500000' or '2.500.000'
    match = re.search(r"\d[\d.,]*\d", text)
    if match:
        digits = re.sub(r"[^\d]", "", match.group())
        return int(digits) if digits else None
    return None


def parse_area_to_float(text: str | None) -> float | None:
    """Extract an area value from text like '95.0 m2' or '63,5 m²'."""
    if not text:
        return None
    match = re.search(r"\d+(?:[.,]\d+)?", text)
    if not match:
        return None
    return float(match.group().replace(",", "."))


def parse_integer_after_label(text: str, label: str) -> int | None:
    """Find *label* in *text* and return the first integer that follows it.

    Example: parse_integer_after_label("Habit. 3", "Habit.") -> 3
    """
    idx = text.find(label)
    if idx == -1:
        return None
    after = text[idx + len(label):]
    match = re.search(r"\d+", after)
    return int(match.group()) if match else None


def extract_bedrooms(text: str) -> int | None:
    """Return the bedroom count from Ciencuadras labels like 'Habit. 3'."""
    for label in ("Habitaciones", "Habit.", "Hab."):
        result = parse_integer_after_label(text, label)
        if result is not None:
            return result
    return None


def extract_bathrooms(text: str) -> int | None:
    """Return the bathroom count from a label like 'Baños 2'."""
    return parse_integer_after_label(text, "Baños")


def extract_parking_spaces(text: str) -> int | None:
    """Return the parking count from a label like 'Garaje 1'."""
    return parse_integer_after_label(text, "Garaje")
