"""Test library-part XML assembler (canonical LP_XMLConverter format)."""

from pathlib import Path
from xml.etree import ElementTree as ET

from gdl_forge.generator.xml_writer import write_part_xml


def test_writes_xml_with_3d_script(tmp_path: Path) -> None:
    out = tmp_path / "t.xml"
    write_part_xml(
        out_path=out,
        name="TestPart",
        guid="deadbeef-0000-0000-0000-000000000000",
        scripts={"3D": "BLOCK 1, 1, 1"},
    )
    assert out.exists()
    root = ET.parse(out).getroot()
    assert root.tag == "Symbol"
    # Canonical format uses Script_3D, not Script with Type attribute
    script3d = root.find("Script_3D")
    assert script3d is not None
    assert "BLOCK 1, 1, 1" in script3d.text


def test_writes_multiple_scripts(tmp_path: Path) -> None:
    out = tmp_path / "m.xml"
    write_part_xml(
        out_path=out,
        name="Multi",
        guid="beef0000-0000-0000-0000-000000000000",
        scripts={
            "3D": "BLOCK 1, 1, 1",
            "2D": "RECT2 0, 0, 1, 1",
        },
    )
    root = ET.parse(out).getroot()
    assert root.find("Script_3D") is not None
    assert root.find("Script_2D") is not None


def test_guid_uppercased_as_main_guid(tmp_path: Path) -> None:
    out = tmp_path / "x.xml"
    write_part_xml(
        out_path=out,
        name="MyPart",
        guid="aabbccdd-0000-0000-0000-000000000000",
        scripts={"3D": "BLOCK 1, 1, 1"},
    )
    root = ET.parse(out).getroot()
    # Canonical: MainGUID attribute (uppercase), no Name/GUID attribute
    main_guid = root.get("MainGUID")
    assert main_guid is not None
    assert main_guid == main_guid.upper()


def test_ancestry_and_paramsection_present(tmp_path: Path) -> None:
    out = tmp_path / "req.xml"
    write_part_xml(
        out_path=out,
        name="Required",
        guid="00000000-0000-0000-0000-000000000001",
        scripts={"3D": "BLOCK 1, 1, 1"},
    )
    root = ET.parse(out).getroot()
    assert root.find("Ancestry") is not None
    assert root.find("ParamSection") is not None
