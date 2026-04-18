"""Test Jinja2 GDL template renderer."""

from pathlib import Path

import pytest

from gdl_forge.datamodel.schema import Part, System
from gdl_forge.template.renderer import TemplateRenderError, render_template


def test_renders_placeholder(tmp_path: Path) -> None:
    tpl = tmp_path / "t.gdl.j2"
    tpl.write_text("! DN {{ dn_haupt }}\nBLOCK {{ size }}, 1, 1\n")
    part = Part(system="Block", typ="Block", dn_haupt=100)
    system = System(name="Block", material="Generic")

    result = render_template(tpl, part=part, system=system, extra={"size": 1.0})

    assert "! DN 100" in result
    assert "BLOCK 1.0, 1, 1" in result


def test_gdl_number_uses_dot(tmp_path: Path) -> None:
    tpl = tmp_path / "t.gdl.j2"
    tpl.write_text("{{ 3.5 | gdl_number }}")
    part = Part(system="X", typ="Y")
    system = System(name="X", material="m")

    result = render_template(tpl, part=part, system=system)
    assert result.strip() == "3.5"


def test_si_meter_converts_mm(tmp_path: Path) -> None:
    tpl = tmp_path / "t.gdl.j2"
    tpl.write_text("{{ 100 | si_meter }}")
    part = Part(system="X", typ="Y")
    system = System(name="X", material="m")

    result = render_template(tpl, part=part, system=system)
    assert result.strip() == "0.1"


def test_missing_template_raises(tmp_path: Path) -> None:
    part = Part(system="X", typ="Y")
    system = System(name="X", material="m")
    with pytest.raises(TemplateRenderError, match="not found"):
        render_template(tmp_path / "missing.gdl.j2", part=part, system=system)


def test_undefined_raises(tmp_path: Path) -> None:
    tpl = tmp_path / "t.gdl.j2"
    tpl.write_text("{{ does_not_exist }}")
    part = Part(system="X", typ="Y")
    system = System(name="X", material="m")
    with pytest.raises(TemplateRenderError, match="undefined"):
        render_template(tpl, part=part, system=system)
