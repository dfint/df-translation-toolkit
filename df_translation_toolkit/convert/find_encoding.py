from collections import Counter
from collections.abc import Iterable
from operator import itemgetter
from typing import TextIO

from df_translation_toolkit.convert.hardcoded_po_to_csv import prepare_dictionary
from df_translation_toolkit.utils.po_utils import simple_read_po

DEFAULT_ENCODINGS = ("cp437", "cp850", "cp852", "cp857", "cp866", "cp1251", "latin3")


def rank_encodings(
    po_file: TextIO,
    encodings: Iterable[str] = DEFAULT_ENCODINGS,
) -> list[tuple[str, int]]:
    """Rank encodings by how many characters hardcoded_to_csv would replace."""
    characters: Counter[str] = Counter()
    for original, translation in prepare_dictionary(simple_read_po(po_file)):
        characters.update(original)
        characters.update(translation)

    if not characters:
        message = "No translations to export."
        raise ValueError(message)

    # Test each distinct character only once per encoding, even for large catalogs.
    results = []
    for encoding in dict.fromkeys(encodings):
        replacements = 0
        for character, count in characters.items():
            try:
                character.encode(encoding)
            except UnicodeEncodeError:
                replacements += count
        results.append((encoding, replacements))
    return sorted(results, key=itemgetter(1))
