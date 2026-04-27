"""Tests for text_cleaning utility functions."""

import pytest

from src.rental_scraper.utils.text_cleaning import (
    clean_whitespace,
    extract_bathrooms,
    extract_bedrooms,
    extract_parking_spaces,
    normalize_whitespace,
    parse_area_to_float,
    parse_cop,
    parse_float,
    parse_int,
    parse_integer_after_label,
    parse_price_to_int,
)


class TestParseCop:
    def test_standard_format(self):
        assert parse_cop("$ 2.500.000") == 2500000

    def test_no_spaces(self):
        assert parse_cop("1800000") == 1800000

    def test_none_input(self):
        assert parse_cop(None) is None

    def test_empty_string(self):
        assert parse_cop("") is None

    def test_no_digits(self):
        assert parse_cop("precio no disponible") is None


class TestParseFloat:
    def test_area_with_unit(self):
        assert parse_float("75 m²") == 75.0

    def test_decimal_comma(self):
        assert parse_float("63,5 m²") == 63.5

    def test_none_input(self):
        assert parse_float(None) is None

    def test_no_number(self):
        assert parse_float("sin datos") is None


class TestParseInt:
    def test_bedrooms(self):
        assert parse_int("3 hab.") == 3

    def test_bathrooms(self):
        assert parse_int("2 baños") == 2

    def test_none_input(self):
        assert parse_int(None) is None

    def test_no_number(self):
        assert parse_int("N/A") is None


class TestCleanWhitespace:
    def test_collapses_internal_spaces(self):
        assert clean_whitespace("  hola   mundo  ") == "hola mundo"

    def test_none_input(self):
        assert clean_whitespace(None) is None

    def test_only_whitespace(self):
        assert clean_whitespace("   ") is None


class TestNormalizeWhitespace:
    def test_collapses_internal_whitespace(self):
        assert normalize_whitespace("  Apto   El Poblado  ") == "Apto El Poblado"

    def test_strips_leading_trailing(self):
        assert normalize_whitespace("  hello  ") == "hello"

    def test_none_returns_none(self):
        assert normalize_whitespace(None) is None

    def test_empty_string_returns_none(self):
        assert normalize_whitespace("") is None

    def test_whitespace_only_returns_none(self):
        assert normalize_whitespace("   \t\n  ") is None

    def test_already_clean_string_unchanged(self):
        assert normalize_whitespace("Medellín") == "Medellín"


class TestParsePriceToInt:
    def test_label_with_comma_separator(self):
        assert parse_price_to_int("Administración incluida: $5,200,000") == 5200000

    def test_dollar_with_dot_separator(self):
        assert parse_price_to_int("$ 2.500.000") == 2500000

    def test_dollar_no_separator(self):
        assert parse_price_to_int("$1800000") == 1800000

    def test_bare_number_with_dots(self):
        assert parse_price_to_int("2.500.000") == 2500000

    def test_none_returns_none(self):
        assert parse_price_to_int(None) is None

    def test_empty_string_returns_none(self):
        assert parse_price_to_int("") is None

    def test_no_digits_returns_none(self):
        assert parse_price_to_int("precio no disponible") is None


class TestParseAreaToFloat:
    def test_decimal_point(self):
        assert parse_area_to_float("95.0 m2") == 95.0

    def test_integer_area(self):
        assert parse_area_to_float("75 m²") == 75.0

    def test_decimal_comma(self):
        assert parse_area_to_float("63,5 m²") == 63.5

    def test_none_returns_none(self):
        assert parse_area_to_float(None) is None

    def test_no_number_returns_none(self):
        assert parse_area_to_float("sin datos") is None


class TestParseIntegerAfterLabel:
    def test_habit_label(self):
        assert parse_integer_after_label("Habit. 3", "Habit.") == 3

    def test_banos_label(self):
        assert parse_integer_after_label("Baños 2", "Baños") == 2

    def test_garaje_label(self):
        assert parse_integer_after_label("Garaje 1", "Garaje") == 1

    def test_label_missing_returns_none(self):
        assert parse_integer_after_label("Baños 2", "Garaje") is None

    def test_no_digit_after_label_returns_none(self):
        assert parse_integer_after_label("Habit. N/A", "Habit.") is None

    def test_digit_embedded_in_suffix(self):
        assert parse_integer_after_label("Habitaciones 4 disponibles", "Habitaciones") == 4


class TestExtractBedrooms:
    def test_habit_abbreviation(self):
        assert extract_bedrooms("Habit. 3") == 3

    def test_full_label(self):
        assert extract_bedrooms("Habitaciones 2") == 2

    def test_hab_abbreviation(self):
        assert extract_bedrooms("Hab. 1") == 1

    def test_no_match_returns_none(self):
        assert extract_bedrooms("Baños 2") is None


class TestExtractBathrooms:
    def test_banos_label(self):
        assert extract_bathrooms("Baños 2") == 2

    def test_single_bathroom(self):
        assert extract_bathrooms("Baños 1") == 1

    def test_no_match_returns_none(self):
        assert extract_bathrooms("Habit. 3") is None


class TestExtractParkingSpaces:
    def test_garaje_label(self):
        assert extract_parking_spaces("Garaje 1") == 1

    def test_two_spaces(self):
        assert extract_parking_spaces("Garaje 2") == 2

    def test_no_match_returns_none(self):
        assert extract_parking_spaces("Baños 2") is None
