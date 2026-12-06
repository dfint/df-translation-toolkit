import csv
from io import StringIO

from loguru import logger

from df_translation_toolkit.convert.hardcoded_po_to_csv import convert


def test_convert_preserves_spaces_and_warns() -> None:
    po_file = StringIO('msgid " Original "\nmsgstr "Translation"\n')
    csv_file = StringIO()
    warnings: list[str] = []
    sink = logger.add(warnings.append, level="WARNING")
    try:
        convert(po_file, csv_file, preserve_spaces=True)
    finally:
        logger.remove(sink)

    csv_file.seek(0)
    assert list(csv.reader(csv_file)) == [[" Original ", "Translation"]]
    assert len(warnings) == 1
    assert "Leading whitespace differs" in warnings[0]
    assert "Trailing whitespace differs" in warnings[0]
