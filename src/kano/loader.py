"""Load and validate Kano survey responses from CSV files."""

import re
import warnings
from pathlib import Path

import pandas as pd

from kano.exceptions import MalformedSurveyError, UnknownAnswerError
from kano.models import Answer, FeatureAnswers, Survey

_QUESTION_TYPE = re.compile(r"dysfunctional|functional", re.IGNORECASE)
_QUESTION_LABEL = re.compile(r"^\s*Q\s*\d+\s*\(\s*functional\s*\)\s*:\s*", re.IGNORECASE)
_BOILERPLATE = re.compile(r"^how would you feel if\b\s*", re.IGNORECASE)
_ANSWERS = {
    "i like it": Answer.LIKE,
    "i expect it": Answer.EXPECT,
    "i expect it / it must be that way": Answer.EXPECT,
    "i am neutral": Answer.NEUTRAL,
    "i can live with it": Answer.TOLERATE,
    "i can tolerate it / i can live with it": Answer.TOLERATE,
    "i do not like it": Answer.DISLIKE,
    "i dislike it": Answer.DISLIKE,
}


def _normalize(text: str) -> str:
    """Normalize case and whitespace for matching survey text."""
    return " ".join(text.lower().split())


def _question_pairs(columns: list[str]) -> list[tuple[str, str]]:
    """Pair question columns by their shared label in functional column order."""
    functional = []
    dysfunctional: dict[str, list[str]] = {}
    for column in columns:
        marker = _QUESTION_TYPE.search(column)
        if marker is None:
            continue
        label = column[: marker.start()].strip(" \t([:-")
        if not label:
            label = column[marker.end() :].strip(" \t)]-:")
        label = _normalize(label)
        if marker.group().lower() == "dysfunctional":
            dysfunctional.setdefault(label, []).append(column)
        else:
            functional.append((label, column))

    if not functional and not dysfunctional:
        raise MalformedSurveyError("CSV contains no functional or dysfunctional question columns")

    pairs = []
    for label, column in functional:
        partners = dysfunctional.get(label, [])
        if not partners:
            raise MalformedSurveyError(f"Functional column {column!r} has no dysfunctional partner")
        pairs.append((column, partners.pop(0)))

    for partners in dysfunctional.values():
        if partners:
            raise MalformedSurveyError(
                f"Dysfunctional column {partners[0]!r} has no functional partner"
            )
    return pairs


def _feature_name(header: str) -> str:
    """Extract the feature description from a functional question header."""
    description, replacements = _QUESTION_LABEL.subn("", header, count=1)
    if not replacements:
        return header
    description = _BOILERPLATE.sub("", " ".join(description.split())).strip(" ?")
    return description[0].upper() + description[1:] if description else header


def _parse_answer(value: str, row_number: int, column: str) -> Answer:
    """Translate a response or report its CSV location and original value."""
    try:
        return _ANSWERS[_normalize(value)]
    except KeyError as error:
        raise UnknownAnswerError(
            f"Unknown answer at row {row_number}, column {column!r}: {value!r}"
        ) from error


def load_survey(path: Path) -> Survey:
    """Load survey responses from a file and return the validated survey.

    Raises:
        MalformedSurveyError: If the file's survey structure is invalid.
        UnknownAnswerError: If a response contains an unsupported answer.
    """
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", pd.errors.ParserWarning)
            frame = pd.read_csv(path, dtype=str, keep_default_na=False, index_col=False)
    except FileNotFoundError as error:
        raise MalformedSurveyError(f"Survey file not found: {path}") from error
    except pd.errors.EmptyDataError as error:
        raise MalformedSurveyError(f"Survey CSV is empty: {path}") from error
    except (OSError, UnicodeError, pd.errors.ParserError, pd.errors.ParserWarning) as error:
        raise MalformedSurveyError(f"Could not read survey CSV {path}: {error}") from error

    question_pairs = _question_pairs(list(frame.columns))
    features = []
    survey_warnings = []
    for functional, dysfunctional in question_pairs:
        name = _feature_name(functional)
        pairs = []
        skipped = 0
        responses = frame[[functional, dysfunctional]].itertuples(index=False, name=None)
        for row_number, (present, absent) in enumerate(responses, start=2):
            if not present.strip() or not absent.strip():
                skipped += 1
                continue
            pairs.append(
                (
                    _parse_answer(present, row_number, functional),
                    _parse_answer(absent, row_number, dysfunctional),
                )
            )
        if skipped:
            survey_warnings.append(f"{name}: skipped {skipped} respondents with missing answers")
        features.append(FeatureAnswers(name=name, pairs=pairs))

    return Survey(respondent_count=len(frame), features=features, warnings=survey_warnings)
