"""Subprocess wrapper for LP_XMLConverter.

Note: the exact subcommand (``x2l``, ``l2s``, ...) varies by Archicad version.
We default to ``x2l`` with ``-img`` and revise after empirical testing.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


class LPConverterError(RuntimeError):
    pass


def convert_xml_to_gsm(
    xml_path: Path,
    out_dir: Path,
    *,
    lp_converter: Path,
    timeout: int = 30,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [str(lp_converter), "x2l", "-img", str(xml_path), str(out_dir)]

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise LPConverterError(f"LP_XMLConverter timeout ({timeout}s) for {xml_path.name}") from exc

    if result.returncode != 0:
        raise LPConverterError(f"LP_XMLConverter failed for {xml_path.name}: {result.stderr.strip()}")

    gsm_path = out_dir / f"{xml_path.stem}.gsm"
    if not gsm_path.exists():
        raise LPConverterError(f"LP_XMLConverter returned 0 but {gsm_path.name} missing")
    return gsm_path
