"""HTTP endpoints for Kano response classification and feature ranking."""

from typing import Annotated, Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from kano import analysis, classifier
from kano.models import Answer, Category, FeatureResult

app = FastAPI(title="Kano Model Analyzer")

AnswerName = Literal["LIKE", "EXPECT", "NEUTRAL", "TOLERATE", "DISLIKE"]
CategoryCount = Annotated[int, Field(ge=0, strict=True)]


class ClassifyRequest(BaseModel):
    """Names of the two supported Kano answers."""

    functional: AnswerName
    dysfunctional: AnswerName


class ClassifyResponse(BaseModel):
    """Kano category returned for one answer pair."""

    category: Category


class RankRequest(BaseModel):
    """Feature name and nonnegative integer category counts."""

    name: str
    counts: dict[Category, CategoryCount]


@app.post("/classify", response_model=ClassifyResponse)
def classify(request: ClassifyRequest) -> ClassifyResponse:
    """Classify the supplied functional and dysfunctional answers."""
    category = classifier.classify(Answer[request.functional], Answer[request.dysfunctional])
    return ClassifyResponse(category=category)


@app.post("/rank", response_model=list[FeatureResult])
def rank(features: list[RankRequest]) -> list[FeatureResult]:
    """Calculate feature summaries and return them in core ranking order."""
    results = []
    for feature in features:
        counts = {category: feature.counts.get(category, 0) for category in Category}
        better, worse = analysis.calculate_better_worse(counts)
        results.append(
            FeatureResult(
                name=feature.name,
                counts=counts,
                total=sum(counts.values()),
                dominant=analysis.dominant_category(counts),
                better=better,
                worse=worse,
            )
        )
    return analysis.rank_features(results)
