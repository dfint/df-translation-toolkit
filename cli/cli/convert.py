import typer

from df_translation_toolkit.convert import clean_po, hardcoded_po_to_csv, objects_po_to_csv

app = typer.Typer()
app.command(name="clean_po")(clean_po.main)
app.command(name="hardcoded_to_csv")(hardcoded_po_to_csv.main)
app.command(name="objects_to_csv")(objects_po_to_csv.main)
