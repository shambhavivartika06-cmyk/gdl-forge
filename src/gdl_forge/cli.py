"""gdl-forge CLI entrypoint."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from gdl_forge.datamodel.loader import load_library
from gdl_forge.generator.orchestrator import build_library
from gdl_forge.template.renderer import render_template
from gdl_forge.validation.validator import check_part, load_rules

app = typer.Typer(
    name="gdl-forge",
    help="Parametric Archicad GDL library generator.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def validate(
    library_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
) -> None:
    """Validate a library against rules.yaml (no .gsm produced)."""
    library = load_library(library_path)
    rules_path = library_path / "rules.yaml"
    if not rules_path.exists():
        console.print("[yellow]No rules.yaml - nothing to validate[/yellow]")
        return
    rules = load_rules(rules_path)

    errors = []
    warnings = []
    for part in library.parts:
        for v in check_part(part, rules):
            (errors if v.level == "error" else warnings).append(v)

    if errors:
        console.print(f"[red]FAIL {len(errors)} errors[/red]")
        for v in errors:
            console.print(f"  [red]{v.rule_id}[/red]: {v.message}")
    if warnings:
        console.print(f"[yellow]WARN {len(warnings)} warnings[/yellow]")
        for v in warnings:
            console.print(f"  [yellow]{v.rule_id}[/yellow]: {v.message}")
    if not errors and not warnings:
        console.print(f"[green]OK all {len(library.parts)} parts valid[/green]")
    if errors:
        raise typer.Exit(code=1)


@app.command()
def build(
    library_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    out: Path = typer.Option(Path("dist"), "--out", "-o"),
    skip_validation: bool = typer.Option(False, "--skip-validation"),
    lcf: str | None = typer.Option(None, "--lcf", help="Bundle results into out/<name>.lcf"),
) -> None:
    """Build a library: validate then render and generate .gsm."""
    if not skip_validation:
        rules_path = library_path / "rules.yaml"
        if rules_path.exists():
            library = load_library(library_path)
            rules = load_rules(rules_path)
            errors = [v for p in library.parts for v in check_part(p, rules) if v.level == "error"]
            if errors:
                console.print(f"[red]FAIL Aborting build: {len(errors)} errors[/red]")
                for v in errors:
                    console.print(f"  [red]{v.rule_id}[/red]: {v.message}")
                raise typer.Exit(code=1)

    console.print(f"[bold]Building[/bold] {library_path}[bold] -> [/bold]{out}")
    results = build_library(library_path, out, lcf_name=lcf)
    console.print(
        f"[green]OK {len(results.succeeded)}[/green] / [red]FAIL {len(results.failed)}[/red]"
    )
    for name, reason in results.failed:
        console.print(f"  [red]FAIL[/red] {name}: {reason}")
    if results.lcf_path:
        console.print(f"[green]Packaged -> {results.lcf_path}[/green]")
    if results.failed:
        raise typer.Exit(code=1)


@app.command()
def render(
    library_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    out: Path = typer.Option(Path(".tmp/rendered"), "--out", "-o"),
) -> None:
    """Render all parts' 3D scripts to .gdl text files (no .gsm conversion)."""
    out.mkdir(parents=True, exist_ok=True)
    library = load_library(library_path)
    templates_dir = library_path / "templates"
    count = 0
    for part in library.parts:
        template_path = templates_dir / f"{part.typ.lower()}.gdl.j2"
        system = library.systems[part.system]
        rendered = render_template(template_path, part=part, system=system)
        bits = [part.system, part.typ]
        if part.dn_haupt is not None:
            bits.append(f"DN{part.dn_haupt}")
        if part.winkel is not None:
            bits.append(f"{part.winkel}deg")
        (out / ("_".join(bits) + ".gdl")).write_text(rendered, encoding="utf-8")
        count += 1
    console.print(f"[green]Rendered {count} parts[/green] -> {out}")


@app.command(name="test")
def test_cmd(
    library_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
) -> None:
    """Run golden-file tests for a library."""
    import subprocess as sp
    proc = sp.run(["pytest", "tests/golden/", "-v", "-k", library_path.name])
    raise typer.Exit(code=proc.returncode)


if __name__ == "__main__":
    app()
