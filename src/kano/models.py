"""Shared data models for Kano Model Analyzer."""

from dataclasses import dataclass
from enum import Enum


class Answer(Enum):
    """Supported answers to functional and dysfunctional survey questions."""

    LIKE = "Like"
    EXPECT = "Expect"
    NEUTRAL = "Neutral"
    TOLERATE = "Tolerate"
    DISLIKE = "Dislike"


class Category(str, Enum):
    """Kano classification categories."""

    A = "A"
    O = "O"
    M = "M"
    I = "I"
    R = "R"
    Q = "Q"


@dataclass(frozen=True)
class FeatureAnswers:
    """Survey answer pairs for one feature, in functional/dysfunctional order."""

    name: str
    pairs: list[tuple[Answer, Answer]]


@dataclass(frozen=True)
class Survey:
    """Loaded survey responses grouped by feature."""

    respondent_count: int
    features: list[FeatureAnswers]
    warnings: list[str]


@dataclass(frozen=True)
class FeatureResult:
    """Classification counts and satisfaction coefficients for one feature."""

    name: str
    counts: dict[Category, int]
    total: int
    dominant: str
    better: float
    worse: float
