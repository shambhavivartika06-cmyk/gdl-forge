"""Test YAML+CSV loader."""

from pathlib import Path

import pytest

from gdl_forge.datamodel.loader import LoaderError, load_library


def _minimal(root: Path) -> None:
    (root / "parts").mkdir()
    (root / "systems.yaml").write_text(
        "library:\n  name: hello\n  version: 0.1.0\n"
        "systems:\n  Block:\n    material: m\n    color: c\n",
        encoding="utf-8",
    )
    (root / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel\nBlock,Rohr,100,0\n", encoding="utf-8"
    )


def test_loads_minimal(tmp_path: Path) -> None:
    _minimal(tmp_path)
    lib = load_library(tmp_path)
    assert lib.name == "hello"
    assert "Block" in lib.systems
    assert len(lib.parts) == 1


def test_loads_multiple_csvs(tmp_path: Path) -> None:
    _minimal(tmp_path)
    (tmp_path / "parts" / "q.csv").write_text(
        "system,typ,dn_haupt,winkel\nBlock,Bogen,100,45\n", encoding="utf-8"
    )
    lib = load_library(tmp_path)
    assert len(lib.parts) == 2


def test_missing_systems_errors(tmp_path: Path) -> None:
    with pytest.raises(LoaderError, match=r"systems\.yaml"):
        load_library(tmp_path)


def test_no_parts_dir_ok(tmp_path: Path) -> None:
    (tmp_path / "systems.yaml").write_text(
        "library:\n  name: e\n  version: 0.1.0\nsystems:\n  X:\n    material: m\n    color: c\n",
        encoding="utf-8",
    )
    lib = load_library(tmp_path)
    assert lib.parts == []


def test_blank_rows_skipped(tmp_path: Path) -> None:
    _minimal(tmp_path)
    (tmp_path / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel\n\nBlock,Rohr,100,0\n\n", encoding="utf-8"
    )
    lib = load_library(tmp_path)
    assert len(lib.parts) == 1
