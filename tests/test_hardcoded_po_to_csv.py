import csv
from io import StringIO

import pytest
from loguru import logger

from df_translation_toolkit.convert.hardcoded_po_to_csv import convert
from df_translation_toolkit.validation.validation_models import (
    Diagnostics,
    ProblemInfo,
    ProblemSeverity,
    ValidationProblem,
)


@pytest.mark.parametrize(
    "original, translation, expected_translation, expected_warnings",
    [
        (" Original ", "Translation", "Translation", ["Leading whitespace differs", "Trailing whitespace differs"]),
        ("Original", "\u200b Translation", " Translation", ["Leading whitespace differs"]),
        (" Original ", " .Translation\u00a0text ", " .Translation text ", ["Spaces before leading punctuation"]),
    ],
)
def test_convert_preserves_spaces_and_warns(
    original: str,
    translation: str,
    expected_translation: str,
    expected_warnings: list[str],
) -> None:
    po_file = StringIO(f'msgid "{original}"\nmsgstr "{translation}"\n')
    csv_file = StringIO()
    diagnostics = Diagnostics()
    warnings: list[str] = []
    sink = logger.add(warnings.append, level="WARNING")
    try:
        convert(po_file, csv_file, diagnostics, preserve_spaces=True)
    finally:
        logger.remove(sink)

    csv_file.seek(0)
    assert list(csv.reader(csv_file)) == [[original, expected_translation]]
    assert len(warnings) == 1
    for warning in expected_warnings:
        assert warning in warnings[0]
    assert diagnostics.problems == [
        ProblemInfo(
            original,
            translation,
            [ValidationProblem(message, ProblemSeverity.WARNING) for message in expected_warnings],
        ),
    ]


@pytest.mark.parametrize(
    "preserve_spaces, expected_translation",
    [(False, " Translation - text "), (True, "Translation - text")],
)
def test_convert_always_cleans_unicode(*, preserve_spaces: bool, expected_translation: str) -> None:
    po_file = StringIO('msgid " Original "\nmsgstr "Translation\u3000—\u00a0text"\n')
    csv_file = StringIO()

    convert(po_file, csv_file, preserve_spaces=preserve_spaces)

    csv_file.seek(0)
    assert list(csv.reader(csv_file)) == [[" Original ", expected_translation]]
