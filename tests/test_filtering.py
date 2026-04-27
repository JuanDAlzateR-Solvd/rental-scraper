"""Tests for URL filtering / ethical scraping constraints."""

import pytest

from src.rental_scraper.utils.filtering import is_scrapeable_url


class TestIsScapeableUrl:
    def test_allowed_browse_path(self):
        assert is_scrapeable_url("https://www.ciencuadras.com/arriendo/apartamento/medellin")

    def test_allowed_paginated_path(self):
        assert is_scrapeable_url("https://www.ciencuadras.com/arriendo/apartamento/medellin/2")

    def test_blocked_search_path(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/search/apartamentos")

    def test_blocked_q_param(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/arriendo?q=medellin")

    def test_blocked_v_param(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/arriendo?v=1")

    def test_blocked_f_param(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/arriendo?f=price")

    def test_blocked_d_param(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/arriendo?d=something")

    def test_blocked_autopauta_param(self):
        assert not is_scrapeable_url("https://www.ciencuadras.com/arriendo?autopauta=1")

    def test_allowed_unrelated_param(self):
        assert is_scrapeable_url("https://www.ciencuadras.com/arriendo/apartamento/medellin?pagina=2")
