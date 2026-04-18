"""Typed data-model for gdl-forge libraries."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class System(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(..., min_length=1)
    material: str = Field(..., min_length=1)
    color: str | None = None
    einsatzbereich: str | None = None
    dn_reihe: list[int] = Field(default_factory=list)
    norm: str | None = None


class Part(BaseModel):
    model_config = ConfigDict(extra="allow")

    system: str = Field(..., min_length=1)
    typ: str = Field(..., min_length=1)
    dn_haupt: int | None = None
    dn_abzweig: int | None = None
    winkel: float | None = None
    laenge_mm: int | None = None
    sohle: str | None = None
    einbaulage: str | None = None
    norm_ref: str | None = None


class Library(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(..., min_length=1)
    version: str = Field(..., min_length=1)
    systems: dict[str, System]
    parts: list[Part] = Field(default_factory=list)
    norm_basis: str | None = None
    language: str = "de"

    @model_validator(mode="after")
    def _parts_reference_known_systems(self) -> Library:
        known = set(self.systems.keys())
        for i, part in enumerate(self.parts):
            if part.system not in known:
                raise ValueError(
                    f"Part #{i} references unknown system '{part.system}'. "
                    f"Known systems: {sorted(known)}"
                )
        return self
