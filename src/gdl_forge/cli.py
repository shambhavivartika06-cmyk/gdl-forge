"""gdl-forge CLI entrypoint."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from gdl_forge.generator.orchestrator import build_library

app = typer.Typer(
    name="gdl-forge",
    help="Parametric Archicad GDL library generator.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def build(
    library_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    out: Path = typer.Option(Path("dist"), "--out", "-o"),
) -> None:
    """Build a library: render templates and generate .gsm files."""
    console.print(f"[bold]Building[/bold] {library_path}[bold] -> [/bold]{out}")
    results = build_library(library_path, out)
    console.print(
        f"[green]OK {len(results.succeeded)}[/green] / [red]FAIL {len(results.failed)}[/red]"
    )
    for name, reason in results.failed:
        console.print(f"  [red]FAIL[/red] {name}: {reason}")
    if results.failed:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
