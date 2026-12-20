"""Text report formatting interfaces."""

from kano.models import FeatureResult


def format_summary_table(results: list[FeatureResult]) -> str:
    """Format feature summaries as a readable text table.

    Raises:
        TypeError: If the results contain values that are not FeatureResult objects.
        NotImplementedError: Until summary formatting is implemented.
    """
    raise NotImplementedError
