import pytest

from df_translation_toolkit.validation.validate_general import validate_spaces
from df_translation_toolkit.validation.validation_models import ProblemSeverity, ValidationProblem


@pytest.mark.parametrize(
    "original, translation, expected_messages",
    [
        ("Original", "Translation", []),
        (" Original", " Translation", []),
        ("Original  ", "Translation  ", []),
        (" Original ", " Translation ", []),
        (".Original text", ".Translated  text", []),
        (" Original ", "Translation", ["Leading whitespace differs", "Trailing whitespace differs"]),
        (" Original", " .Translation", ["Spaces before leading punctuation"]),
    ],
)
def test_validate_spaces(original: str, translation: str, expected_messages: list[str]) -> None:
    assert validate_spaces(original, translation) == [
        ValidationProblem(message, ProblemSeverity.WARNING) for message in expected_messages
    ]
