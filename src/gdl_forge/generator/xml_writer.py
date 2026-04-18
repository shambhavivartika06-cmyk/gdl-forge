"""Assemble a library-part XML file from rendered scripts.

Canonical form understood by LP_XMLConverter (verified empirically against
LP_XMLConverter 29.0.0). Root element is ``<Symbol>`` with required
``<Ancestry>`` and ``<ParamSection>`` children, plus ``<Script_3D>`` etc.
"""

from __future__ import annotations

from pathlib import Path

# Minimal ParamSection template — required by LP_XMLConverter even for objects
# that declare no custom parameters.
_PARAM_SECTION = """\
<ParamSection SectVersion="27" SectionFlags="0" SubIdent="0">
  <ParamSectHeader>
    <AutoHotspots>false</AutoHotspots>
    <StatBits/>
    <WDLeftFrame>0</WDLeftFrame>
    <WDRightFrame>0</WDRightFrame>
    <WDTopFrame>0</WDTopFrame>
    <WDBotFrame>0</WDBotFrame>
    <LayFlags>65535</LayFlags>
    <WDMirrorThickness>0</WDMirrorThickness>
    <WDWallInset>0</WDWallInset>
  </ParamSectHeader>
  <Parameters>
    <Length Name="A">
      <Description><![CDATA[""]]></Description>
      <Fix/>
      <Value>1</Value>
    </Length>
    <Length Name="B">
      <Description><![CDATA[""]]></Description>
      <Fix/>
      <Value>1</Value>
    </Length>
    <Length Name="ZZYZX">
      <Description><![CDATA[""]]></Description>
      <Fix/>
      <Value>1</Value>
    </Length>
  </Parameters>
</ParamSection>"""

# Map from generic script type names to LP_XMLConverter tag names.
_SCRIPT_TAG: dict[str, str] = {
    "3D": "Script_3D",
    "2D": "Script_2D",
    "MASTER": "Script_1D",
    "PR": "Script_PR",
    "VL": "Script_VL",
    "UI": "Script_UI",
    "FWM": "Script_FWM",
    "BWM": "Script_BWM",
}


def write_part_xml(
    *,
    out_path: Path,
    name: str,
    guid: str,
    scripts: dict[str, str],
) -> None:
    """Write a canonical LP_XMLConverter-compatible XML file.

    Parameters
    ----------
    out_path:
        Destination path for the XML file.
    name:
        Library part name (used as file stem; stored via filename convention).
    guid:
        UUID for the MainGUID attribute (any valid UUID string).
    scripts:
        Mapping of script type to GDL source code.
        Supported keys: ``"3D"``, ``"2D"``, ``"MASTER"``, ``"PR"``,
        ``"VL"``, ``"UI"``, ``"FWM"``, ``"BWM"``.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Build script sections
    script_sections: list[str] = []
    for script_type, body in scripts.items():
        tag = _SCRIPT_TAG.get(script_type, f"Script_{script_type}")
        section = (
            f'<{tag} SectVersion="20" SectionFlags="0" SubIdent="0">\n'
            f"<![CDATA[\n{body}\n]]>\n"
            f"</{tag}>"
        )
        script_sections.append(section)

    guid_upper = guid.upper()
    scripts_xml = "\n".join(script_sections)

    xml = f"""\
<?xml version="1.0" encoding="UTF-8"?>
<Symbol IsArchivable="false" IsPlaceable="true" MainGUID="{guid_upper}" MigrationValue="Normal" Owner="0" Signature="0" Version="46">
<Ancestry SectVersion="1" SectionFlags="0" SubIdent="0" Template="false">
</Ancestry>
{_PARAM_SECTION}
{scripts_xml}
</Symbol>
"""
    out_path.write_text(xml, encoding="utf-8")
