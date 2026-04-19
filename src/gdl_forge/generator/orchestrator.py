"""Coordinate load -> render -> xml -> convert."""

from __future__ import annotations

import os
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path

from gdl_forge.config import resolve_lp_converter
from gdl_forge.datamodel.loader import load_library
from gdl_forge.datamodel.schema import Library, Part, System
from gdl_forge.generator.packager import PackagerError, package_lcf
from gdl_forge.generator.xml_writer import write_part_xml
from gdl_forge.template.renderer import render_template
from gdl_forge.xmlconverter.wrapper import LPConverterError, convert_xml_to_gsm

FORGE_GUID_NAMESPACE = uuid.UUID("8b5f5e3b-5f6d-4d1a-8e2a-1c7e5d0a9f10")


@dataclass
class BuildResults:
    succeeded: list[Path] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)
    lcf_path: Path | None = None


def part_name(library: Library, part: Part) -> str:
    """Build a unique, human-readable identifier for a part.

    Includes every distinguishing field so two parts that differ only in length,
    sohle, einbaulage etc. get distinct names — and therefore distinct uuid5 GUIDs.
    """
    bits = [library.name, part.system, part.typ]
    if part.dn_haupt is not None:
        bits.append(f"DN{part.dn_haupt}")
    if part.dn_abzweig is not None:
        bits.append(f"DN{part.dn_abzweig}")
    if part.winkel is not None:
        bits.append(f"{int(part.winkel)}deg" if part.winkel.is_integer() else f"{part.winkel}deg")
    if part.laenge_mm is not None:
        bits.append(f"L{part.laenge_mm}")
    if part.sohle is not None:
        bits.append(part.sohle)
    if part.einbaulage is not None:
        bits.append(part.einbaulage)
    return "_".join(bits)


def _part_guid(name: str) -> str:
    return str(uuid.uuid5(FORGE_GUID_NAMESPACE, name))


def _pick_template(templates_dir: Path, part: Part) -> Path:
    return templates_dir / f"{part.typ.lower()}.gdl.j2"


# Default 2D script: project the 3D body axonometrically.
# Mode 3 = symbolic with hidden lines, angle 270 = top-down, mask 2 = visible+hidden.
# Without a 2D script Archicad shows a generic placeholder thumbnail and an empty
# floor-plan symbol. PROJECT2 derives both automatically from the 3D geometry.
_DEFAULT_2D_SCRIPT = "PROJECT2 3, 270, 2"


def _build_one_part(
    name: str,
    template_path: Path,
    part: Part,
    system: System,
    xml_dir: Path,
    gsm_dir: Path,
    lp_converter: Path,
) -> Path:
    """Worker — top-level so ThreadPoolExecutor can reference it cleanly."""
    rendered = render_template(template_path, part=part, system=system)
    xml_path = xml_dir / f"{name}.xml"
    write_part_xml(
        out_path=xml_path,
        name=name,
        guid=_part_guid(name),
        scripts={"3D": rendered, "2D": _DEFAULT_2D_SCRIPT},
    )
    return convert_xml_to_gsm(xml_path, gsm_dir, lp_converter=lp_converter)


def build_library(library_dir: Path, out_dir: Path, *, lcf_name: str | None = None) -> BuildResults:
    library = load_library(library_dir)
    templates_dir = library_dir / "templates"
    xml_dir = out_dir / ".tmp" / "xml"
    gsm_dir = out_dir / "gsm"
    xml_dir.mkdir(parents=True, exist_ok=True)
    gsm_dir.mkdir(parents=True, exist_ok=True)
    lp_converter = resolve_lp_converter()
    max_workers = max(1, (os.cpu_count() or 2) - 1)

    results = BuildResults()
    futures: dict = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for part in library.parts:
            name = part_name(library, part)
            template_path = _pick_template(templates_dir, part)
            system = library.systems[part.system]
            fut = pool.submit(
                _build_one_part,
                name, template_path, part, system, xml_dir, gsm_dir, lp_converter,
            )
            futures[fut] = name
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                results.succeeded.append(fut.result())
            except Exception as exc:
                results.failed.append((name, str(exc)))
    if lcf_name and results.succeeded:
        lcf_path = out_dir / f"{lcf_name}.lcf"
        try:
            package_lcf(gsm_dir, lcf_path, lp_converter=lp_converter)
            results.lcf_path = lcf_path
        except PackagerError as exc:
            results.failed.append((lcf_name, f"LCF packaging: {exc}"))
    return results
