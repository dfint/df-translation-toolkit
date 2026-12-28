from io import StringIO

import pytest

from df_translation_toolkit.convert.find_encoding import rank_encodings


def test_rank_encodings_counts_repeated_characters_and_preserves_ties() -> None:
    po = StringIO('msgid "Test"\nmsgstr "яяé"\n')
    assert rank_encodings(po, ["ascii", "cp1251", "cp866", "cp850", "cp1251"]) == [
        ("cp1251", 1),
        ("cp866", 1),
        ("cp850", 2),
        ("ascii", 3),
    ]


def test_rank_encodings_checks_both_csv_fields_after_cleanup() -> None:
    po = StringIO(
        """msgid "Café"
msgstr "A\u2014B"

msgid "я"
msgstr "я"

msgid "ю"
msgstr ""
""",
    )
    assert rank_encodings(po, ["ascii", "cp437"]) == [("cp437", 0), ("ascii", 1)]


def test_default_encodings_include_a_lossless_match() -> None:
    po = StringIO('msgid "Test"\nmsgstr "Привет"\n')
    results = dict(rank_encodings(po))
    assert results["cp1251"] == 0
    assert results["cp437"] == len("Привет")


def test_no_exportable_translations() -> None:
    with pytest.raises(ValueError, match="No translations"):
        rank_encodings(StringIO('msgid "Test"\nmsgstr ""\n'))


def test_unknown_encoding() -> None:
    with pytest.raises(LookupError, match="unknown-code-page"):
        rank_encodings(StringIO('msgid "Test"\nmsgstr "Text"\n'), ["unknown-code-page"])
