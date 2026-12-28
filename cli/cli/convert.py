from pathlib import Path
from typing import Annotated

import typer

from df_translation_toolkit.convert import clean_po, find_encoding, hardcoded_po_to_csv, objects_po_to_csv

app = typer.Typer()
app.command(name="clean_po")(clean_po.main)
app.command(name="hardcoded_to_csv")(hardcoded_po_to_csv.main)
app.command(name="objects_to_csv")(objects_po_to_csv.main)


@app.command(name="find_encoding")
def find_encoding_command(
    po_file: Annotated[Path, typer.Argument(exists=True, dir_okay=False, readable=True)],
    encodings: Annotated[list[str] | None, typer.Argument(help="Code pages to compare, e.g. cp437 cp1251.")] = None,
) -> None:
    """Compare character replacement counts before running hardcoded_to_csv."""
    try:
        with po_file.open(encoding="utf-8") as source:
            results = find_encoding.rank_encodings(source, encodings or find_encoding.DEFAULT_ENCODINGS)
    except (LookupError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc

    print("Encoding\tReplacements")
    for encoding, replacements in results:
        print(f"{encoding}\t{replacements}")
