"""Test Pydantic data-model schema."""

import pytest
from pydantic import ValidationError

from gdl_forge.datamodel.schema import Library, Part, System


def test_system_valid() -> None:
    System(name="HT", material="PP", color="grey")


def test_system_rejects_empty_name() -> None:
    with pytest.raises(ValidationError):
        System(name="", material="PP", color="grey")


def test_part_minimal() -> None:
    part = Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45)
    assert part.system == "HT"
    assert part.dn_abzweig is None


def test_library_bundles_systems_and_parts() -> None:
    lib = Library(
        name="test",
        version="0.1.0",
        systems={"HT": System(name="HT", material="PP", color="grey")},
        parts=[Part(system="HT", typ="Bogen", dn_haupt=100, winkel=45)],
    )
    assert len(lib.parts) == 1


def test_library_rejects_unknown_system() -> None:
    with pytest.raises(ValidationError, match="unknown system"):
        Library(
            name="test",
            version="0.1.0",
            systems={"HT": System(name="HT", material="PP", color="grey")},
            parts=[Part(system="ZZ", typ="Bogen", dn_haupt=100, winkel=45)],
        )
