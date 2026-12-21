"""Tests for feature extraction, asynchronous fetching, and the suggest command."""

import asyncio
import csv
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest

from kano import cli, scraper
from kano.exceptions import InvalidUrlError


def test_extract_features_collects_items_and_headings() -> None:
    """Include valid list items and headings in document order."""
    html = """
    <h2>Product highlights</h2>
    <ul><li>Fast setup for new teams</li><li>Reliable daily reports</li></ul>
    """
    assert scraper.extract_features(html) == [
        "Product highlights",
        "Fast setup for new teams",
        "Reliable daily reports",
    ]


def test_extract_features_prefers_lists_under_feature_headings() -> None:
    """Ignore unrelated list items when a matching heading is present."""
    html = """
    <ul><li>Unrelated navigation item</li></ul>
    <h2>Key Benefits</h2>
    <ul><li>Automatic backups every day</li></ul>
    <h2>Pricing details</h2>
    <ul><li>Additional unrelated detail</li></ul>
    """
    assert scraper.extract_features(html) == [
        "Key Benefits",
        "Automatic backups every day",
        "Pricing details",
    ]


def test_extract_features_filters_lengths_and_case_insensitive_duplicates() -> None:
    """Keep ordered unique text only when it falls within the accepted length."""
    too_long = "x" * 121
    html = f"""
    <ul>
      <li>Eight 88</li>
      <li>Seven!!</li>
      <li>Case Sensitive Item</li>
      <li>case sensitive item</li>
      <li>{too_long}</li>
    </ul>
    """
    assert scraper.extract_features(html) == ["Eight 88", "Case Sensitive Item"]


@pytest.mark.parametrize("html", ["", "<main><p>No candidates</p></main>"])
def test_extract_features_returns_empty_for_pages_without_candidates(html: str) -> None:
    """Return an empty list when no list items or headings are present."""
    assert scraper.extract_features(html) == []


def _mock_http_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Install an AsyncClient factory backed only by deterministic mock responses."""
    def handler(request: httpx.Request) -> httpx.Response:
        """Return page content or a simulated network failure based on the URL path."""
        if request.url.path == "/success":
            return httpx.Response(
                200,
                text="<ul><li>Fast account setup</li></ul>",
                request=request,
            )
        if request.url.path == "/missing":
            return httpx.Response(404, text="Not found", request=request)
        raise httpx.ConnectTimeout("connection timed out", request=request)

    transport = httpx.MockTransport(handler)
    async_client = httpx.AsyncClient

    def client_factory(*, timeout: float) -> httpx.AsyncClient:
        """Create an async client using the mock transport."""
        return async_client(transport=transport, timeout=timeout)

    monkeypatch.setattr(scraper.httpx, "AsyncClient", client_factory)


def test_fetch_all_returns_success_and_individual_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Keep a successful response when other requests fail."""
    _mock_http_client(monkeypatch)
    urls = [
        "https://example.test/success",
        "https://example.test/missing",
        "https://example.test/timeout",
    ]

    fetched = asyncio.run(scraper.fetch_all(urls, max_concurrent=2))

    assert "Fast account setup" in fetched[urls[0]]
    assert isinstance(fetched[urls[1]], httpx.HTTPStatusError)
    assert isinstance(fetched[urls[2]], httpx.ConnectTimeout)


def test_suggest_features_returns_features_and_readable_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Extract successful pages and report failures without stopping the batch."""
    _mock_http_client(monkeypatch)
    urls = [
        "https://example.test/success",
        "https://example.test/missing",
        "https://example.test/timeout",
    ]

    features, errors = scraper.suggest_features(urls, max_concurrent=2)

    assert features == {urls[0]: ["Fast account setup"]}
    assert set(errors) == {urls[1], urls[2]}
    assert "HTTPStatusError" in errors[urls[1]]
    assert "ConnectTimeout" in errors[urls[2]]


@pytest.mark.parametrize("url", ["ftp://x.com", "not a url", ""])
def test_suggest_features_rejects_invalid_urls(url: str) -> None:
    """Reject unsupported schemes and URLs without an HTTP hostname."""
    with pytest.raises(InvalidUrlError):
        scraper.suggest_features([url])


def test_suggest_command_displays_features_and_exports_csv(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Print numbered candidates, report errors, and write the requested CSV."""
    url = "https://example.test/product"
    monkeypatch.setattr(
        cli.scraper,
        "suggest_features",
        Mock(return_value=({url: ["Fast setup", "Daily reports"]}, {"bad": "Connection failed"})),
    )
    output_path = tmp_path / "candidates.csv"

    assert cli.main(["suggest", url, "--out", str(output_path)]) == 0

    captured = capsys.readouterr()
    assert f"{url}\n  1. Fast setup\n  2. Daily reports" in captured.out
    assert "Failed: bad: Connection failed" in captured.err
    with output_path.open(encoding="utf-8", newline="") as output_file:
        assert list(csv.reader(output_file)) == [
            ["source_url", "candidate_feature"],
            [url, "Fast setup"],
            [url, "Daily reports"],
        ]


def test_suggest_command_returns_failure_without_candidates(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Return exit code one when all pages fail or produce no candidates."""
    monkeypatch.setattr(
        cli.scraper,
        "suggest_features",
        Mock(return_value=({}, {"https://example.test/bad": "Timed out"})),
    )

    assert cli.main(["suggest", "https://example.test/bad"]) == 1
    assert "Timed out" in capsys.readouterr().err
