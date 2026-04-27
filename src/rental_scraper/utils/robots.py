"""Fetches and caches robots.txt; exposes is_allowed(url) for our User-Agent."""

import logging
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests

USER_AGENT = "medellin-rental-scraper"

logger = logging.getLogger(__name__)


class RobotsChecker:
    def __init__(self, base_url: str, session: requests.Session) -> None:
        self._parser = RobotFileParser()
        self._permissive = False  # True when robots.txt could not be fetched
        robots_url = urljoin(base_url.rstrip("/") + "/", "robots.txt")
        self._fetch(robots_url, session)

    def _fetch(self, robots_url: str, session: requests.Session) -> None:
        try:
            resp = session.get(robots_url, timeout=10)
            resp.raise_for_status()
            self._parser.parse(resp.text.splitlines())
        except requests.RequestException as exc:
            # Treat fetch failure as permissive (standard convention).
            # An uninitialised RobotFileParser denies everything in Python 3.12+,
            # so we track the failure explicitly instead of relying on parser defaults.
            logger.warning("Could not fetch robots.txt (%s); assuming all paths allowed.", exc)
            self._permissive = True

    def is_allowed(self, url: str) -> bool:
        if self._permissive:
            return True
        return self._parser.can_fetch(USER_AGENT, url)
