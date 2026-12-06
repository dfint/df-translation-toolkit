import re
from collections.abc import Iterable
from pathlib import Path
from typing import TextIO

from loguru import logger

from df_translation_toolkit.utils import csv_utils
from df_translation_toolkit.utils.fix_translated_strings import cleanup_string, fix_spaces
from df_translation_toolkit.utils.po_utils import simple_read_po
from df_translation_toolkit.validation.validation_models import ProblemInfo, ProblemSeverity, ValidationProblem


def prepare_dictionary(
    dictionary: Iterable[tuple[str, str]],
    *,
    preserve_spaces: bool = False,
) -> Iterable[tuple[str, str]]:
    for original_string, translation in dictionary:
        if original_string and translation and translation != original_string:
            fixed_translation = fix_spaces(original_string, translation)
            if preserve_spaces:
                problems = []
                if re.findall(r"^\s*", original_string) != re.findall(r"^\s*", translation):
                    problems.append(ValidationProblem("Leading whitespace differs", ProblemSeverity.WARNING))
                if re.findall(r"\s*\Z", original_string) != re.findall(r"\s*\Z", translation):
                    problems.append(ValidationProblem("Trailing whitespace differs", ProblemSeverity.WARNING))
                if not problems and fixed_translation != translation:
                    problems.append(ValidationProblem("Spaces before leading punctuation", ProblemSeverity.WARNING))
                if problems:
                    logger.warning("\n{}", ProblemInfo(original_string, translation, problems))
                yield original_string, re.sub(r"\S+", lambda match: cleanup_string(match[0]), translation)
            else:
                yield original_string, cleanup_string(fixed_translation)


def convert(po_file: TextIO, csv_file: TextIO, *, preserve_spaces: bool = False) -> None:
    dictionary = simple_read_po(po_file)
    csv_writer = csv_utils.writer(csv_file)

    for original_string, translation in prepare_dictionary(dictionary, preserve_spaces=preserve_spaces):
        csv_writer.writerow([original_string, translation])


def main(po_file: Path, csv_file: Path, encoding: str, *, preserve_spaces: bool = False) -> None:
    """
    Convert a po file into a csv file in a specified encoding
    """

    with (
        po_file.open("r", encoding="utf-8") as pofile,
        csv_file.open("w", newline="", encoding=encoding, errors="replace") as outfile,
    ):
        convert(pofile, outfile, preserve_spaces=preserve_spaces)
