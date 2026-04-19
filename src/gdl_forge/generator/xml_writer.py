"""Assemble a library-part XML file from rendered scripts.

Canonical form understood by LP_XMLConverter (verified empirically against
LP_XMLConverter 29.0.0). Root element is ``<Symbol>`` with required
``<Ancestry>``, ``<ParamSection>`` children, plus ``<Script_3D>`` etc.

Ancestry MainGUIDs identify the subtype chain. For a generic placeable
Object, the minimum chain is:
  1. Library Part Root: F938E33A-329D-4A36-BE3E-85E126820996
  2. Model Element / Object subtype: 103E8D2C-8230-42E1-9597-46F84CCE28C0

Without this chain, Archicad accepts the binary but does not classify the
part as a placeable Object — it appears in the Library Manager tree but
cannot be selected in Object-Settings.
"""

from __future__ import annotations

from pathlib import Path

# Default ancestry for a placeable Object subtype.
_DEFAULT_ANCESTRY_GUIDS: tuple[str, ...] = (
    "F938E33A-329D-4A36-BE3E-85E126820996",
    "103E8D2C-8230-42E1-9597-46F84CCE28C0",
)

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
    ancestry_guids: tuple[str, ...] = _DEFAULT_ANCESTRY_GUIDS,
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

    ancestry_lines = "\n".join(f"  <MainGUID>{g.upper()}</MainGUID>" for g in ancestry_guids)

    symbol_open = (
        f'<Symbol IsArchivable="false" IsPlaceable="true" MainGUID="{guid_upper}" '
        f'MigrationValue="Normal" Owner="0" Signature="0" Version="46">'
    )

    xml = f"""\
<?xml version="1.0" encoding="UTF-8"?>
{symbol_open}
<Ancestry SectVersion="1" SectionFlags="0" SubIdent="0" Template="false">
{ancestry_lines}
</Ancestry>
<CalledMacros SectVersion="2" SectionFlags="0" SubIdent="0">
</CalledMacros>
{_PARAM_SECTION}
{scripts_xml}
</Symbol>
"""
    out_path.write_text(xml, encoding="utf-8")
