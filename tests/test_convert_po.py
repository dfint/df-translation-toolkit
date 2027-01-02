from pathlib import Path

import pytest
from babel.messages.catalog import Catalog
from babel.messages.pofile import read_po, write_po

from df_translation_toolkit.convert import clean_po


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
