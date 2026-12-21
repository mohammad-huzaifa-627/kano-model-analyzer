"""Extract product feature candidates from web pages."""

import asyncio
from urllib.parse import urlsplit

import httpx
from bs4 import BeautifulSoup

from kano.exceptions import InvalidUrlError

_MIN_TEXT_LENGTH = 8
_MAX_TEXT_LENGTH = 120
_FEATURE_HEADING_TERMS = ("feature", "benefit", "what you get")


def _clean_candidates(texts: list[str]) -> list[str]:
    """Strip, length-filter, and case-insensitively deduplicate candidate text."""
    candidates = []
    seen = set()
    for text in texts:
        cleaned = " ".join(text.split())
        normalized = cleaned.casefold()
        if _MIN_TEXT_LENGTH <= len(cleaned) <= _MAX_TEXT_LENGTH and normalized not in seen:
            candidates.append(cleaned)
            seen.add(normalized)
    return candidates


def extract_features(html: str) -> list[str]:
    """Extract useful list items and headings from an HTML page."""
    soup = BeautifulSoup(html, "html.parser")
    headings = soup.find_all(["h2", "h3"])
    preferred_headings = [
        heading
        for heading in headings
        if any(
            term in heading.get_text(" ", strip=True).casefold()
            for term in _FEATURE_HEADING_TERMS
        )
    ]

    if preferred_headings:
        selected_list_items = set()
        for heading in preferred_headings:
            for element in heading.find_all_next(["h2", "h3", "li"]):
                if element.name in {"h2", "h3"}:
                    break
                selected_list_items.add(id(element))
    else:
        selected_list_items = {id(item) for item in soup.find_all("li")}

    candidates = [
        element.get_text(" ", strip=True)
        for element in soup.find_all(["li", "h2", "h3"])
        if element.name in {"h2", "h3"} or id(element) in selected_list_items
    ]
    return _clean_candidates(candidates)


async def fetch_page(client: httpx.AsyncClient, url: str) -> str:
    """Fetch one page and return its text, raising for HTTP error statuses."""
    response = await client.get(url)
    response.raise_for_status()
    return response.text


async def fetch_all(
    urls: list[str],
    max_concurrent: int = 5,
    timeout: float = 10.0,
) -> dict[str, str | Exception]:
    """Fetch pages concurrently, preserving individual failures in the result."""
    if max_concurrent < 1:
        raise ValueError("max_concurrent must be greater than zero")

    semaphore = asyncio.Semaphore(max_concurrent)
    # Async helps hide many network waits; the CPU-bound analysis code gains no benefit from it.
    async with httpx.AsyncClient(timeout=timeout) as client:

        async def fetch_limited(url: str) -> str:
            """Fetch one URL while holding a concurrency slot."""
            async with semaphore:
                return await fetch_page(client, url)

        results: list[str | BaseException] = await asyncio.gather(
            *(fetch_limited(url) for url in urls),
            return_exceptions=True,
        )

    fetched: dict[str, str | Exception] = {}
    for url, result in zip(urls, results, strict=True):
        if isinstance(result, BaseException):
            if not isinstance(result, Exception):
                raise result
            fetched[url] = result
        else:
            fetched[url] = result
    return fetched


def _validate_url(url: str) -> None:
    """Require an absolute HTTP or HTTPS URL with a hostname."""
    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
    except ValueError as error:
        raise InvalidUrlError(f"Invalid URL {url!r}: {error}") from error
    if parsed.scheme not in {"http", "https"} or not hostname:
        raise InvalidUrlError(
            f"Invalid URL {url!r}: expected an HTTP or HTTPS URL with a hostname"
        )


def suggest_features(
    urls: list[str],
    max_concurrent: int = 5,
) -> tuple[dict[str, list[str]], dict[str, str]]:
    """Validate URLs, fetch pages, and extract feature candidates from successful pages."""
    for url in urls:
        _validate_url(url)

    fetched = asyncio.run(fetch_all(urls, max_concurrent=max_concurrent))
    features_by_url = {}
    errors_by_url = {}
    for url, result in fetched.items():
        if isinstance(result, Exception):
            message = str(result).strip()
            errors_by_url[url] = f"{type(result).__name__}: {message}".rstrip(": ")
        else:
            features_by_url[url] = extract_features(result)
    return features_by_url, errors_by_url
