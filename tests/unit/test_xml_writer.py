"""Test library-part XML assembler."""

from pathlib import Path
from xml.etree import ElementTree as ET

from gdl_forge.generator.xml_writer import write_part_xml


def test_writes_xml_with_3d_script(tmp_path: Path) -> None:
    out = tmp_path / "t.xml"
    write_part_xml(
        out_path=out,
        name="TestPart",
        guid="deadbeef",
        scripts={"3D": "BLOCK 1, 1, 1"},
    )
    assert out.exists()
    root = ET.parse(out).getroot()
    assert root.tag == "Symbol"
    scripts = root.findall("Script")
    assert len(scripts) == 1
    assert scripts[0].get("Type") == "3D"
    assert "BLOCK 1, 1, 1" in scripts[0].text


def test_writes_multiple_scripts(tmp_path: Path) -> None:
    out = tmp_path / "m.xml"
    write_part_xml(
        out_path=out,
        name="Multi",
        guid="beef",
        scripts={
            "3D": "BLOCK 1, 1, 1",
            "2D": "RECT2 0, 0, 1, 1",
        },
    )
    root = ET.parse(out).getroot()
    assert {s.get("Type") for s in root.findall("Script")} == {"3D", "2D"}


def test_name_and_guid_attributes(tmp_path: Path) -> None:
    out = tmp_path / "x.xml"
    write_part_xml(out_path=out, name="MyPart", guid="aaaa", scripts={"3D": "BLOCK 1, 1, 1"})
    root = ET.parse(out).getroot()
    assert root.get("Name") == "MyPart"
    assert root.get("GUID") == "aaaa"
