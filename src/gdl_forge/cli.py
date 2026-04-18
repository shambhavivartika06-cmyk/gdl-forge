"""gdl-forge CLI entrypoint."""

from pathlib import Path

import typer

app = typer.Typer(
    name="gdl-forge",
    help="Parametric Archicad GDL library generator.",
    no_args_is_help=True,
    invoke_without_command=True,
)


@app.callback()
def _main(ctx: typer.Context) -> None:
    """gdl-forge: Parametric Archicad GDL library generator."""


@app.command()
def build(
    library_path: Path = typer.Argument(..., help="Path to library directory"),
    out: Path = typer.Option(Path("dist"), "--out", "-o"),
) -> None:
    """Build a library: render templates and generate .gsm files."""
    typer.echo(f"Building {library_path} → {out}")
    typer.echo("(skeleton — not yet implemented)")


if __name__ == "__main__":
    app()
