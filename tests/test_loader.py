"""Tests for loading and validating Google Forms survey CSV files."""

import csv
from pathlib import Path

import pytest

from kano.exceptions import MalformedSurveyError, UnknownAnswerError
from kano.loader import load_survey
from kano.models import Answer, FeatureAnswers

_FUNCTIONAL = "Q1 (Functional): How would you feel if  search   was available?"
_DYSFUNCTIONAL = "Q1 (Dysfunctional): How would you feel if search was unavailable?"
_SECOND_FUNCTIONAL = "Q2 (Functional): How would you feel if notifications were available?"
_SECOND_DYSFUNCTIONAL = "Q2 (Dysfunctional): How would you feel if notifications were unavailable?"


def _write_csv(tmp_path: Path, headers: list[str], rows: list[list[str]]) -> Path:
    """Write a survey fixture to a temporary CSV file."""
    path = tmp_path / "survey.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)
    return path


def test_load_valid_survey_matches_labels_and_preserves_feature_order(tmp_path: Path) -> None:
    """Pair separated and reordered question columns by label, ignoring metadata."""
    path = _write_csv(
        tmp_path,
        [
            "Timestamp",
            _FUNCTIONAL,
            _SECOND_DYSFUNCTIONAL,
            "Email",
            _SECOND_FUNCTIONAL,
            _DYSFUNCTIONAL,
        ],
        [
            [
                "2026-01-01",
                " I LIKE  IT ",
                "I dislike it",
                "a@example.com",
                "I am neutral",
                "I expect it",
            ],
            [
                "2026-01-02",
                "I can live with it",
                "I like it",
                "b@example.com",
                "I expect it",
                "I do not like it",
            ],
        ],
    )
    survey = load_survey(path)
    assert survey.respondent_count == 2
    assert survey.features == [
        FeatureAnswers(
            "Search was available",
            [(Answer.LIKE, Answer.EXPECT), (Answer.TOLERATE, Answer.DISLIKE)],
        ),
        FeatureAnswers(
            "Notifications were available",
            [(Answer.NEUTRAL, Answer.DISLIKE), (Answer.EXPECT, Answer.LIKE)],
        ),
    ]
    assert survey.warnings == []


@pytest.mark.parametrize(
    "headers", [[_FUNCTIONAL], [_DYSFUNCTIONAL], [_FUNCTIONAL, _SECOND_DYSFUNCTIONAL]]
)
def test_load_rejects_missing_partner(tmp_path: Path, headers: list[str]) -> None:
    """Report an unmatched functional or dysfunctional question."""
    path = _write_csv(tmp_path, headers, [["I like it"] * len(headers)])
    with pytest.raises(MalformedSurveyError, match="partner"):
        load_survey(path)


def test_load_rejects_no_question_columns(tmp_path: Path) -> None:
    """Report a CSV containing only metadata."""
    path = _write_csv(tmp_path, ["Timestamp", "Email"], [["now", "a@example.com"]])
    with pytest.raises(MalformedSurveyError, match="question columns"):
        load_survey(path)


def test_load_matches_labels_after_question_type(tmp_path: Path) -> None:
    """Match a feature label following its question type when there is no prefix."""
    path = _write_csv(
        tmp_path,
        [
            "Functional: Search",
            "Dysfunctional: Alerts",
            "Functional: Alerts",
            "Dysfunctional: Search",
        ],
        [["I like it", "I am neutral", "I expect it", "I dislike it"]],
    )
    assert load_survey(path).features == [
        FeatureAnswers("Functional: Search", [(Answer.LIKE, Answer.DISLIKE)]),
        FeatureAnswers("Functional: Alerts", [(Answer.EXPECT, Answer.NEUTRAL)]),
    ]


def test_load_rejects_unknown_answer(tmp_path: Path) -> None:
    """Identify the CSV row, column and value of an unsupported response."""
    path = _write_csv(tmp_path, [_FUNCTIONAL, _DYSFUNCTIONAL], [["Maybe", "I like it"]])
    with pytest.raises(UnknownAnswerError) as error:
        load_survey(path)
    message = str(error.value)
    assert "row 2" in message
    assert _FUNCTIONAL in message
    assert "Maybe" in message


def test_load_skips_missing_answers_only_for_affected_feature(tmp_path: Path) -> None:
    """Skip blank and whitespace-only cells and count all respondent rows."""
    path = _write_csv(
        tmp_path,
        [_FUNCTIONAL, _DYSFUNCTIONAL, _SECOND_FUNCTIONAL, _SECOND_DYSFUNCTIONAL],
        [
            ["", "I like it", "I like it", "I dislike it"],
            ["I like it", "  ", "I like it", "I am neutral"],
            ["I like it", "I am neutral", "I like it", "I dislike it"],
        ],
    )
    survey = load_survey(path)
    assert survey.respondent_count == 3
    assert survey.features[0].pairs == [(Answer.LIKE, Answer.NEUTRAL)]
    assert len(survey.features[1].pairs) == 3
    assert survey.warnings == ["Search was available: skipped 2 respondents with missing answers"]


def test_load_rejects_empty_file(tmp_path: Path) -> None:
    """Report an empty CSV file with a clear message."""
    path = tmp_path / "empty.csv"
    path.touch()
    with pytest.raises(MalformedSurveyError, match="empty"):
        load_survey(path)


def test_load_rejects_missing_file(tmp_path: Path) -> None:
    """Report a nonexistent CSV path."""
    with pytest.raises(MalformedSurveyError, match="not found"):
        load_survey(tmp_path / "missing.csv")


def test_load_rejects_unreadable_csv(tmp_path: Path) -> None:
    """Wrap malformed CSV parsing errors in the survey exception."""
    path = tmp_path / "broken.csv"
    path.write_text('"unclosed quote', encoding="utf-8")
    with pytest.raises(MalformedSurveyError, match="Could not read"):
        load_survey(path)


def test_load_distinguishes_dysfunctional_case_insensitively(tmp_path: Path) -> None:
    """Recognize a dysfunctional column appearing before its functional partner."""
    path = _write_csv(
        tmp_path,
        [_DYSFUNCTIONAL.upper(), _FUNCTIONAL.lower()],
        [["I dislike it", "I like it"]],
    )
    survey = load_survey(path)
    assert survey.features == [
        FeatureAnswers("Search was available", [(Answer.LIKE, Answer.DISLIKE)])
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I expect it", Answer.EXPECT),
        ("I expect it / it must be that way", Answer.EXPECT),
        ("I can live with it", Answer.TOLERATE),
        ("I can tolerate it / I can live with it", Answer.TOLERATE),
        ("I do not like it", Answer.DISLIKE),
        ("I dislike it", Answer.DISLIKE),
    ],
)
def test_load_accepts_answer_variants(tmp_path: Path, text: str, expected: Answer) -> None:
    """Map each documented alternative to its corresponding answer enum."""
    path = _write_csv(tmp_path, [_FUNCTIONAL, _DYSFUNCTIONAL], [[text, text]])
    assert load_survey(path).features[0].pairs == [(expected, expected)]


def test_load_uses_full_header_when_feature_name_cannot_be_derived(tmp_path: Path) -> None:
    """Keep a valid question header that has no extractable description."""
    path = _write_csv(
        tmp_path, ["Q1 (Functional):", "Q1 (Dysfunctional):"], [["I like it", "I dislike it"]]
    )
    assert load_survey(path).features[0].name == "Q1 (Functional):"
