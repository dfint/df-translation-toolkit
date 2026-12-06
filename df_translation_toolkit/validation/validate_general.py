import re
from collections.abc import Iterator

from df_translation_toolkit.utils.fix_translated_strings import fix_spaces
from df_translation_toolkit.validation.validation_models import ProblemSeverity, ValidationProblem


def validate_spaces(original: str, translation: str) -> list[ValidationProblem]:
    problems = []
    if re.findall(r"^\s*", original) != re.findall(r"^\s*", translation):
        problems.append(ValidationProblem("Leading whitespace differs", ProblemSeverity.WARNING))
    if re.findall(r"\s*\Z", original) != re.findall(r"\s*\Z", translation):
        problems.append(ValidationProblem("Trailing whitespace differs", ProblemSeverity.WARNING))
    if not problems and fix_spaces(original, translation) != translation:
        problems.append(ValidationProblem("Spaces before leading punctuation", ProblemSeverity.WARNING))
    return problems


def validate(original: str, translation: str) -> Iterator[ValidationProblem]:
    """Draft for general validation."""
    _ = original, translation
    return iter(())
