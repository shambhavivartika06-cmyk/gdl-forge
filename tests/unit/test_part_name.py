"""Test part_name uniqueness — guards against silent GUID collisions."""

from __future__ import annotations

import uuid

import pytest

from gdl_forge.datamodel.schema import Library, Part, System
from gdl_forge.generator.orchestrator import FORGE_GUID_NAMESPACE, part_name


def _lib(parts: list[Part]) -> Library:
    return Library(
        name="test-lib",
        version="0.1.0",
        systems={"HT": System(name="HT", material="PP")},
        parts=parts,
    )


def test_distinguishes_parts_by_laenge() -> None:
    p500 = Part(system="HT", typ="Rohr", dn_haupt=100, laenge_mm=500)
    p1000 = Part(system="HT", typ="Rohr", dn_haupt=100, laenge_mm=1000)
    lib = _lib([p500, p1000])

    n500 = part_name(lib, p500)
    n1000 = part_name(lib, p1000)

    assert n500 != n1000
    assert "L500" in n500
    assert "L1000" in n1000


def test_distinguishes_parts_by_einbaulage() -> None:
    p_lieg = Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45, einbaulage="liegend")
    p_fall = Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45, einbaulage="fallend")
    lib = _lib([p_lieg, p_fall])

    assert part_name(lib, p_lieg) != part_name(lib, p_fall)


def test_distinguishes_parts_by_sohle() -> None:
    p_z = Part(system="HT", typ="Doppelabzweig", dn_haupt=100, sohle="zentrisch")
    p_e = Part(system="HT", typ="Doppelabzweig", dn_haupt=100, sohle="exzentrisch")
    lib = _lib([p_z, p_e])

    assert part_name(lib, p_z) != part_name(lib, p_e)


@pytest.mark.parametrize(
    "p1,p2",
    [
        (
            Part(system="HT", typ="Rohr", dn_haupt=100, laenge_mm=500),
            Part(system="HT", typ="Rohr", dn_haupt=100, laenge_mm=1000),
        ),
        (
            Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45, einbaulage="liegend"),
            Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45, einbaulage="fallend"),
        ),
    ],
)
def test_unique_names_yield_unique_guids(p1: Part, p2: Part) -> None:
    lib = _lib([p1, p2])
    g1 = uuid.uuid5(FORGE_GUID_NAMESPACE, part_name(lib, p1))
    g2 = uuid.uuid5(FORGE_GUID_NAMESPACE, part_name(lib, p2))
    assert g1 != g2
