"""Load a Library from disk."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import yaml

from gdl_forge.datamodel.schema import Library, Part, System


class LoaderError(RuntimeError):
    pass


def load_library(library_dir: Path) -> Library:
    systems_yaml = library_dir / "systems.yaml"
    if not systems_yaml.exists():
        raise LoaderError(f"Missing systems.yaml in {library_dir}")

    with open(systems_yaml, encoding="utf-8") as f:
        raw: dict[str, Any] = yaml.safe_load(f) or {}

    lib_meta = raw.get("library", {})
    systems_raw = raw.get("systems", {})
    if not isinstance(systems_raw, dict):
        raise LoaderError("systems.yaml: 'systems' must be a mapping")

    systems = {
        name: System(name=name, **(spec or {}))
        for name, spec in systems_raw.items()
    }

    parts = list(_load_parts(library_dir / "parts"))

    return Library(
        name=lib_meta.get("name", library_dir.name),
        version=lib_meta.get("version", "0.0.0"),
        norm_basis=lib_meta.get("norm-basis") or lib_meta.get("norm_basis"),
        language=lib_meta.get("language", "de"),
        systems=systems,
        parts=parts,
    )


def _load_parts(parts_dir: Path):
    if not parts_dir.exists():
        return
    for csv_path in sorted(parts_dir.glob("*.csv")):
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not any((v or "").strip() for v in row.values()):
                    continue
                yield _row_to_part(row)


def _row_to_part(row: dict[str, str]) -> Part:
    def _i(v: str | None) -> int | None:
        return int(v) if v and v.strip() else None

    def _f(v: str | None) -> float | None:
        return float(v) if v and v.strip() else None

    def _s(v: str | None) -> str | None:
        return v.strip() if v and v.strip() else None

    return Part(
        system=row["system"].strip(),
        typ=row["typ"].strip(),
        dn_haupt=_i(row.get("dn_haupt")),
        dn_abzweig=_i(row.get("dn_abzweig")),
        winkel=_f(row.get("winkel")),
        laenge_mm=_i(row.get("laenge_mm")),
        sohle=_s(row.get("sohle")),
        einbaulage=_s(row.get("einbaulage")),
        norm_ref=_s(row.get("norm_ref")),
    )
