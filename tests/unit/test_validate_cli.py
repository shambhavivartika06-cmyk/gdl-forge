"""Test `gdl-forge validate` command."""

from pathlib import Path

from typer.testing import CliRunner

from gdl_forge.cli import app


def _lib_with_violation(root: Path) -> None:
    (root / "parts").mkdir()
    (root / "systems.yaml").write_text(
        "library:\n  name: demo\n  version: 0.1.0\n"
        "systems:\n  HT:\n    material: PP\n    color: grey\n",
        encoding="utf-8",
    )
    (root / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel,einbaulage\nHT,Bogen,100,87,liegend\n",
        encoding="utf-8",
    )
    (root / "rules.yaml").write_text("""\
rules:
  - id: liegend-max-45
    when:
      field: einbaulage
      equals: liegend
    assert:
      field: winkel
      lte: 45
    norm: "DIN 1986-100"
    level: error
""", encoding="utf-8")


def test_validate_exits_nonzero_on_error(tmp_path: Path) -> None:
    _lib_with_violation(tmp_path)
    runner = CliRunner()
    result = runner.invoke(app, ["validate", str(tmp_path)])
    assert result.exit_code != 0
    assert "liegend-max-45" in result.stdout


def test_validate_exits_zero_on_clean(tmp_path: Path) -> None:
    _lib_with_violation(tmp_path)
    (tmp_path / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel,einbaulage\nHT,Bogen,100,45,liegend\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(app, ["validate", str(tmp_path)])
    assert result.exit_code == 0
