"""Tests for API validation, serialization, and calls into the mocked core."""

from unittest.mock import Mock, call

import pytest
from fastapi.testclient import TestClient

from kano import api
from kano.models import Answer, Category, FeatureResult

client = TestClient(api.app)


def test_classify(monkeypatch: pytest.MonkeyPatch) -> None:
    """Convert API answer names into core enums and serialize the category."""
    classify = Mock(return_value=Category.O)
    monkeypatch.setattr(api.classifier, "classify", classify)
    response = client.post("/classify", json={"functional": "LIKE", "dysfunctional": "DISLIKE"})
    assert response.status_code == 200
    assert response.json() == {"category": "O"}
    classify.assert_called_once_with(Answer.LIKE, Answer.DISLIKE)


@pytest.mark.parametrize("invalid", ["Like", "INVALID", 1, None])
def test_classify_rejects_invalid_answer(monkeypatch: pytest.MonkeyPatch, invalid: object) -> None:
    """Report invalid names clearly with 422 before calling the classifier."""
    classify = Mock()
    monkeypatch.setattr(api.classifier, "classify", classify)
    response = client.post("/classify", json={"functional": invalid, "dysfunctional": "EXPECT"})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"] == ["body", "functional"]
    assert "LIKE" in error["msg"]
    classify.assert_not_called()


def test_rank(monkeypatch: pytest.MonkeyPatch) -> None:
    """Build complete results using the core utilities and preserve ranked order."""
    a_counts = dict.fromkeys(Category, 0)
    a_counts.update({Category.A: 5, Category.I: 1})
    m_counts = dict.fromkeys(Category, 0)
    m_counts[Category.M] = 3
    attractive = FeatureResult("Search", a_counts, 6, "A", 5 / 6, 0.0)
    must_be = FeatureResult("Login", m_counts, 3, "M", 0.0, -1.0)
    calculate = Mock(side_effect=[(5 / 6, 0.0), (0.0, -1.0)])
    dominant = Mock(side_effect=["A", "M"])
    rank = Mock(return_value=[must_be, attractive])
    monkeypatch.setattr(api.analysis, "calculate_better_worse", calculate)
    monkeypatch.setattr(api.analysis, "dominant_category", dominant)
    monkeypatch.setattr(api.analysis, "rank_features", rank)

    response = client.post(
        "/rank",
        json=[
            {"name": "Search", "counts": {"A": 5, "I": 1}},
            {"name": "Login", "counts": {"M": 3}},
        ],
    )
    assert response.status_code == 200
    assert response.json() == [
        {
            "name": "Login",
            "counts": m_counts,
            "total": 3,
            "dominant": "M",
            "better": 0.0,
            "worse": -1.0,
        },
        {
            "name": "Search",
            "counts": a_counts,
            "total": 6,
            "dominant": "A",
            "better": 5 / 6,
            "worse": 0.0,
        },
    ]
    assert calculate.call_args_list == [call(a_counts), call(m_counts)]
    assert dominant.call_args_list == [call(a_counts), call(m_counts)]
    rank.assert_called_once_with([attractive, must_be])


@pytest.mark.parametrize("counts", [{"A": -1}, {"X": 1}, {"A": 1.5}, {"A": True}, {"A": "1"}])
def test_rank_rejects_invalid_counts(monkeypatch: pytest.MonkeyPatch, counts: dict) -> None:
    """Reject invalid categories and non-integer or negative counts before analysis."""
    calculate = Mock()
    monkeypatch.setattr(api.analysis, "calculate_better_worse", calculate)
    response = client.post("/rank", json=[{"name": "Search", "counts": counts}])
    assert response.status_code == 422
    assert "counts" in response.json()["detail"][0]["loc"]
    calculate.assert_not_called()


def test_rank_empty_list(monkeypatch: pytest.MonkeyPatch) -> None:
    """Allow ranking an empty list through the same core entry point."""
    rank = Mock(return_value=[])
    monkeypatch.setattr(api.analysis, "rank_features", rank)
    response = client.post("/rank", json=[])
    assert response.status_code == 200
    assert response.json() == []
    rank.assert_called_once_with([])
