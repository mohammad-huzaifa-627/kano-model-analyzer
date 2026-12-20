"""Survey input loading interfaces."""

from pathlib import Path

from kano.models import Survey


def load_survey(path: Path) -> Survey:
    """Load survey responses from a file and return the validated survey.

    Raises:
        MalformedSurveyError: If the file's survey structure is invalid.
        UnknownAnswerError: If a response contains an unsupported answer.
        NotImplementedError: Until survey loading is implemented.
    """
    raise NotImplementedError
