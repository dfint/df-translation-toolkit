from collections.abc import Iterable
from pathlib import Path
from typing import TextIO

from loguru import logger

from df_translation_toolkit.utils import csv_utils
from df_translation_toolkit.utils.fix_translated_strings import cleanup_string, fix_spaces
from df_translation_toolkit.utils.po_utils import simple_read_po
from df_translation_toolkit.validation.validate_general import validate_spaces
from df_translation_toolkit.validation.validation_models import Diagnostics, ProblemInfo


def prepare_dictionary(
    dictionary: Iterable[tuple[str, str]],
    diagnostics: Diagnostics | None = None,
    *,
    preserve_spaces: bool = False,
) -> Iterable[tuple[str, str]]:
    for original_string, translation in dictionary:
        if original_string and translation and translation != original_string:
            spaced_translation = translation if preserve_spaces else fix_spaces(original_string, translation)
            cleaned_translation = cleanup_string(spaced_translation)
            if preserve_spaces:
                problems = validate_spaces(original_string, cleaned_translation)
                if problems:
                    problem_info = ProblemInfo(original_string, translation, problems)
                    logger.warning("\n{}", problem_info)
                    if diagnostics is not None:
                        diagnostics.add(problem_info)

            yield original_string, cleaned_translation


def convert(
    po_file: TextIO,
    csv_file: TextIO,
    diagnostics: Diagnostics | None = None,
    *,
    preserve_spaces: bool = False,
) -> None:
    dictionary = simple_read_po(po_file)
    csv_writer = csv_utils.writer(csv_file)

    for original_string, translation in prepare_dictionary(dictionary, diagnostics, preserve_spaces=preserve_spaces):
        csv_writer.writerow([original_string, translation])


def main(
    po_file: Path,
    csv_file: Path,
    encoding: str,
    *,
    preserve_spaces: bool = False,
    errors_file_path: Path | None = None,
) -> None:
    """
    Convert a po file into a csv file in a specified encoding
    """

    diagnostics = Diagnostics()
    with (
        po_file.open("r", encoding="utf-8") as pofile,
        csv_file.open("w", newline="", encoding=encoding, errors="replace") as outfile,
    ):
        convert(pofile, outfile, diagnostics, preserve_spaces=preserve_spaces)

    if errors_file_path is not None:
        errors_file_path.write_text(str(diagnostics), encoding="utf-8")
