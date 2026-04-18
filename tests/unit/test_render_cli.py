"""Test `gdl-forge render` command."""

from pathlib import Path

from typer.testing import CliRunner

from gdl_forge.cli import app


def test_render_writes_gdl_files(tmp_path: Path) -> None:
    lib = tmp_path / "lib"
    (lib / "parts").mkdir(parents=True)
    (lib / "templates").mkdir()
    (lib / "systems.yaml").write_text(
        "library:\n  name: r\n  version: 0.1.0\nsystems:\n  X:\n    material: m\n    color: c\n",
        encoding="utf-8",
    )
    (lib / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel\nX,Block,100,0\n", encoding="utf-8"
    )
    (lib / "templates" / "block.gdl.j2").write_text(
        "BLOCK {{ dn_haupt | si_meter }}, 1, 1", encoding="utf-8"
    )
    out = tmp_path / "out"

    runner = CliRunner()
    result = runner.invoke(app, ["render", str(lib), "--out", str(out)])

    assert result.exit_code == 0
    files = list(out.glob("*.gdl"))
    assert len(files) == 1
    assert "BLOCK 0.1" in files[0].read_text()
