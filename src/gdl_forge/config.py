"""Configuration -- LP_XMLConverter path resolution."""

from __future__ import annotations

import os
import platform
from pathlib import Path


class LPConverterNotFoundError(RuntimeError):
    pass


def _default_search_paths() -> list[Path]:
    system = platform.system()
    paths: list[Path] = []
    if system == "Windows":
        for v in (29, 28, 27):
            paths.append(Path(rf"C:\Program Files\GRAPHISOFT\Archicad {v}\LP_XMLConverter.exe"))
    elif system == "Darwin":
        for v in (29, 28, 27):
            mac_path = f"/Applications/Graphisoft/Archicad {v}.app/Contents/MacOS/LP_XMLConverter"
            paths.append(Path(mac_path))
    return paths


def resolve_lp_converter(
    explicit: Path | None = None,
    *,
    search_default_paths: bool = True,
) -> Path:
    """Resolve LP_XMLConverter path.

    Priority: explicit -> env var -> default paths.
    """
    if explicit is not None:
        if not explicit.exists():
            raise LPConverterNotFoundError(f"Explicit path does not exist: {explicit}")
        return explicit

    env_path = os.environ.get("GDL_FORGE_LP_XMLCONVERTER")
    if env_path:
        path = Path(env_path)
        if path.exists():
            return path
        raise LPConverterNotFoundError(f"GDL_FORGE_LP_XMLCONVERTER path missing: {path}")

    if search_default_paths:
        for candidate in _default_search_paths():
            if candidate.exists():
                return candidate

    raise LPConverterNotFoundError(
        "LP_XMLConverter not found. Set GDL_FORGE_LP_XMLCONVERTER or pass --lp-converter PATH."
    )
