import io
from pathlib import Path

import pytest
from babel.messages.catalog import Catalog
from babel.messages.mofile import read_mo
from babel.messages.pofile import read_po, write_po

from df_translation_toolkit.convert import clean_po, text_set_po_to_mo
from df_translation_toolkit.convert.text_set_po_to_mo import (
    convert,
    prepare_translation_messages,
    translate_tag_string,
    validate_translation,
)
from df_translation_toolkit.validation.validation_models import Diagnostics, ProblemSeverity, ValidationProblem


def _write_catalog(path: Path, catalog: Catalog) -> None:
    with path.open("wb") as handle:
        write_po(handle, catalog)


def test_clean_po_cleans_singular_and_plural_entries(tmp_path: Path) -> None:
    input_po = tmp_path / "in.po"
    output_po = tmp_path / "out.po"
    catalog = Catalog(locale="ru")
    catalog.add(" hello world ", string="привет\u00a0мир")
    catalog.add("", string="empty id ignored")
    catalog.add("untranslated", string="")
    catalog.add((" item ", " items "), string=("вещь", "вещи ", ""))
    _write_catalog(input_po, catalog)

    clean_po.main(input_po, output_po)

    with output_po.open("rb") as handle:
        cleaned = read_po(handle)

    assert cleaned[" hello world "].string == " привет мир "
    assert cleaned["untranslated"].string == ""
    assert cleaned[(" item ", " items ")].string == (" вещь ", " вещи ", "")


def test_clean_po_rejects_same_input_and_output_path(tmp_path: Path) -> None:
    po_path = tmp_path / "same.po"
    _write_catalog(po_path, Catalog())

    with pytest.raises(ValueError, match="different file"):
        clean_po.main(po_path, po_path)


def test_text_set_validate_and_translate_tag_string(monkeypatch: pytest.MonkeyPatch) -> None:
    diagnostics = Diagnostics()

    assert validate_translation(" hello ", "привет", diagnostics=diagnostics) == " привет "
    assert not diagnostics.contains_problems()

    # Warning is recorded in diagnostics, but translation is still accepted.
    monkeypatch.setattr(
        text_set_po_to_mo,
        "validate",
        lambda _orig, _trans: iter([ValidationProblem("Minor warning", ProblemSeverity.WARNING)]),
    )
    assert validate_translation(" hello ", "привет", diagnostics=diagnostics) == " привет "
    assert diagnostics.contains_problems()
    assert not diagnostics.contains_errors()

    # Error is recorded in diagnostics and causes translation to be rejected.
    monkeypatch.setattr(
        text_set_po_to_mo,
        "validate",
        lambda _orig, _trans: iter([ValidationProblem("Broken tag", ProblemSeverity.ERROR)]),
    )
    assert validate_translation("Hello [NAME]", "Привет [NAME", diagnostics=diagnostics) is None
    assert diagnostics.contains_errors()
    assert translate_tag_string("Hello [NAME]", "Привет [NAME") is None

    monkeypatch.setattr(text_set_po_to_mo, "validate", lambda _orig, _trans: iter(()))
    assert translate_tag_string("", "non-empty") is None
    assert translate_tag_string("same", "") is None
    assert translate_tag_string("same", "same") is None
    assert translate_tag_string(" hello world ", "привет\u00a0мир") == " привет мир "


def test_text_set_convert_writes_only_valid_translated_entries(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_validate(original: str, _translation: str) -> list[ValidationProblem]:
        if original == "Bad [TAG]":
            return [ValidationProblem("Broken tag", ProblemSeverity.ERROR)]
        return []

    monkeypatch.setattr(text_set_po_to_mo, "validate", fake_validate)

    source_catalog = Catalog()
    source_catalog.add(" hello ", string="привет", context="greet")
    source_catalog.add("same", string="same")
    source_catalog.add("untranslated", string="")
    source_catalog.add("Bad [TAG]", string="Плохой [TAG")

    po_bytes = io.BytesIO()
    write_po(po_bytes, source_catalog)
    po_stream = io.StringIO(po_bytes.getvalue().decode("utf-8"))
    mo_stream = io.BytesIO()
    diagnostics = Diagnostics()

    convert(po_stream, mo_stream, diagnostics=diagnostics)

    mo_stream.seek(0)
    mo_catalog = read_mo(mo_stream)
    translated = [message for message in mo_catalog if message.id]
    assert len(translated) == 1
    assert translated[0].id == " hello "
    assert translated[0].context == "greet"
    assert translated[0].string == " привет "
    assert diagnostics.contains_errors()


def test_prepare_translation_messages_yields_cleaned_messages() -> None:
    catalog = Catalog()
    catalog.add(" world ", string="мир")
    catalog.add("skip", string="skip")

    messages = list(prepare_translation_messages(catalog))

    assert len(messages) == 1
    assert messages[0].id == " world "
    assert messages[0].string == " мир "
