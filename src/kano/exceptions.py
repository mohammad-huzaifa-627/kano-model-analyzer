"""Custom exceptions raised by Kano Model Analyzer."""


class KanoError(Exception):
    """Base exception for errors raised by Kano Model Analyzer."""


class MalformedSurveyError(KanoError):
    """Raised when survey input is malformed."""


class InvalidUrlError(KanoError):
    """Raised when a URL is not an absolute HTTP or HTTPS URL."""


class UnknownAnswerError(MalformedSurveyError):
    """Raised when survey input contains an unsupported answer."""
