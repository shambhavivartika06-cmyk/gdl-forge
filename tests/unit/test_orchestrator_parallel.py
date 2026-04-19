"""Test parallel build."""

from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from gdl_forge.generator.orchestrator import build_library


def test_build_handles_multiple_parts(tmp_path: Path) -> None:
    lib = tmp_path / "lib"
    (lib / "parts").mkdir(parents=True)
    (lib / "templates").mkdir()
    (lib / "systems.yaml").write_text(
        "library:\n  name: p\n  version: 0.1.0\n"
        "systems:\n  Block:\n    material: m\n    color: c\n",
        encoding="utf-8",
    )
    (lib / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt,winkel\n"
        "Block,Block,100,0\nBlock,Block,200,0\nBlock,Block,300,0\n",
        encoding="utf-8",
    )
    (lib / "templates" / "block.gdl.j2").write_text(
        "BLOCK {{ dn_haupt | si_meter }}, 1, 1", encoding="utf-8"
    )

    with patch("gdl_forge.generator.orchestrator.convert_xml_to_gsm") as mock_conv, patch(
        "gdl_forge.generator.orchestrator.resolve_lp_converter",
        return_value=Path("fake_lp.exe"),
    ):
        def fake(xml_path, out_dir, *, lp_converter, timeout=30):
            gsm = out_dir / f"{xml_path.stem}.gsm"
            gsm.write_bytes(b"GSM")
            return gsm
        mock_conv.side_effect = fake

        results = build_library(lib, tmp_path / "dist")

    assert len(results.succeeded) == 3
    assert mock_conv.call_count == 3


def test_build_injects_default_2d_script(tmp_path: Path) -> None:
    """Every part must get an auto-2D script so Archicad shows a real preview."""
    lib = tmp_path / "lib"
    (lib / "parts").mkdir(parents=True)
    (lib / "templates").mkdir()
    (lib / "systems.yaml").write_text(
        "library:\n  name: p\n  version: 0.1.0\nsystems:\n  Block:\n    material: m\n",
        encoding="utf-8",
    )
    (lib / "parts" / "p.csv").write_text(
        "system,typ,dn_haupt\nBlock,Block,100\n", encoding="utf-8"
    )
    (lib / "templates" / "block.gdl.j2").write_text(
        "BLOCK {{ dn_haupt | si_meter }}, 1, 1", encoding="utf-8"
    )

    captured_xml: list[Path] = []

    with patch("gdl_forge.generator.orchestrator.convert_xml_to_gsm") as mock_conv, patch(
        "gdl_forge.generator.orchestrator.resolve_lp_converter",
        return_value=Path("fake_lp.exe"),
    ):
        def fake(xml_path, out_dir, *, lp_converter, timeout=30):
            captured_xml.append(xml_path)
            gsm = out_dir / f"{xml_path.stem}.gsm"
            gsm.write_bytes(b"GSM")
            return gsm
        mock_conv.side_effect = fake

        build_library(lib, tmp_path / "dist")

    assert captured_xml, "build did not produce any XML"
    root = ET.parse(captured_xml[0]).getroot()
    s2d = root.find("Script_2D")
    assert s2d is not None, "Script_2D missing — Archicad will show generic thumbnail"
    assert "PROJECT2" in s2d.text
