from pathlib import Path

from babel.messages.pofile import read_po, write_po

from df_translation_toolkit.utils.fix_translated_strings import cleanup_string, fix_spaces


def main(input_po: Path, output_po: Path) -> None:
    """Clean translated text and spacing and write a PO file."""
    if input_po.resolve() == output_po.resolve() or (output_po.exists() and input_po.samefile(output_po)):
        message = "The output PO must be a different file from the input PO."
        raise ValueError(message)

    with input_po.open("rb") as source:
        catalog = read_po(source, abort_invalid=True)

    for entry in catalog:
        if isinstance(entry.id, str) and entry.id and isinstance(entry.string, str) and entry.string:
            entry.string = cleanup_string(fix_spaces(entry.id, entry.string))
        elif isinstance(entry.id, (list, tuple)) and isinstance(entry.string, (list, tuple)):
            entry.string = tuple(
                cleanup_string(fix_spaces(entry.id[min(index, 1)], translation)) if translation else translation
                for index, translation in enumerate(entry.string)
            )

    with output_po.open("wb") as destination:
        write_po(destination, catalog, include_previous=True)
