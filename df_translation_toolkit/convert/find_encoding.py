from collections.abc import Iterable
from operator import itemgetter
from typing import TextIO

from df_translation_toolkit.convert.hardcoded_po_to_csv import prepare_dictionary
from df_translation_toolkit.utils.po_utils import simple_read_po

DEFAULT_ENCODINGS = ("cp437", "cp850", "cp852", "cp857", "cp866", "cp1251", "latin3")


def _count_replacements(field: str, encoding: str) -> int:
    # Some codecs (e.g. Big5-HKSCS) encode a sequence as a single unit.
    replacements = 0
    while field:
        try:
            field.encode(encoding)
        except UnicodeEncodeError as error:
            replacements += error.end - error.start
            field = field[error.end :]
        else:
            break
    return replacements


def rank_encodings(
    po_file: TextIO,
    encodings: Iterable[str] = DEFAULT_ENCODINGS,
) -> list[tuple[str, int]]:
    """Rank encodings by how many characters hardcoded_to_csv would replace."""
    results = dict.fromkeys(encodings, 0)
    has_rows = False
    for row in prepare_dictionary(simple_read_po(po_file)):
        has_rows = True
        for encoding in results:
            results[encoding] += sum(_count_replacements(field, encoding) for field in row)

    if not has_rows:
        message = "No translations to export."
        raise ValueError(message)

    return sorted(results.items(), key=itemgetter(1))
