"""URL and path validation to enforce ethical scraping constraints."""

from urllib.parse import urlparse

BLOCKED_PATHS = ("/search/",)
BLOCKED_PARAMS = ("q", "v", "f", "d", "autopauta")


def is_scrapeable_url(url: str) -> bool:
    """Return True only if url passes all ethical scraping constraints.

    Blocks:
    - Any path starting with a blocked path segment
    - Any URL containing a blocked query parameter key
    """
    parsed = urlparse(url)

    for blocked in BLOCKED_PATHS:
        if parsed.path.startswith(blocked):
            return False

    if parsed.query:
        param_keys = {kv.split("=")[0] for kv in parsed.query.split("&") if kv}
        if param_keys & set(BLOCKED_PARAMS):
            return False

    return True
