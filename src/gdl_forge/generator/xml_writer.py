"""Assemble a library-part XML file from rendered scripts.

Minimal canonical form: ``<Symbol Name=.. GUID=..>`` with one ``<Script Type="...">``
child per script type. Revised empirically against LP_XMLConverter output.
"""

from __future__ import annotations

from pathlib import Path
from xml.dom import minidom
from xml.etree import ElementTree as ET


def write_part_xml(
    *,
    out_path: Path,
    name: str,
    guid: str,
    scripts: dict[str, str],
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element("Symbol", Name=name, GUID=guid)
    for script_type, body in scripts.items():
        script_el = ET.SubElement(root, "Script", Type=script_type)
        script_el.text = "\n" + body + "\n"

    rough = ET.tostring(root, encoding="utf-8")
    pretty = minidom.parseString(rough).toprettyxml(indent="  ", encoding="utf-8")
    out_path.write_bytes(pretty)
