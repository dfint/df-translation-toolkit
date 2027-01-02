import typer

from cli import convert, create_pot

app = typer.Typer()
app.add_typer(convert.app, name="convert")
app.add_typer(create_pot.app, name="create_pot")
