"""Jinja2-based GDL template renderer."""

from __future__ import annotations

from pathlib import Path

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    TemplateNotFound,
    UndefinedError,
)
from jinja2 import TemplateError as JinjaTemplateError

from gdl_forge.datamodel.schema import Part, System


class TemplateRenderError(RuntimeError):
    pass


def _gdl_number(value: float | int) -> str:
    return f"{value}".replace(",", ".")


def _si_meter(value_mm: float | int) -> str:
    return _gdl_number(float(value_mm) / 1000.0)


def _build_env(template_dir: Path) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters["gdl_number"] = _gdl_number
    env.filters["si_meter"] = _si_meter
    return env


def render_template(
    template_path: Path,
    *,
    part: Part,
    system: System,
    extra: dict | None = None,
) -> str:
    if not template_path.exists():
        raise TemplateRenderError(f"Template not found: {template_path}")

    env = _build_env(template_path.parent)
    context: dict = {
        "system_name": system.name,
        "system_material": system.material,
        "system_color": system.color,
        "typ": part.typ,
        "dn_haupt": part.dn_haupt,
        "dn_abzweig": part.dn_abzweig,
        "winkel": part.winkel,
        "laenge_mm": part.laenge_mm,
        "sohle": part.sohle,
        "einbaulage": part.einbaulage,
        "norm_ref": part.norm_ref,
    }
    if extra:
        context.update(extra)

    try:
        template = env.get_template(template_path.name)
        return template.render(**context)
    except TemplateNotFound as exc:
        raise TemplateRenderError(f"Template not found: {template_path}") from exc
    except UndefinedError as exc:
        raise TemplateRenderError(f"Template {template_path.name}: undefined: {exc}") from exc
    except JinjaTemplateError as exc:
        raise TemplateRenderError(f"Template {template_path.name}: {exc}") from exc
