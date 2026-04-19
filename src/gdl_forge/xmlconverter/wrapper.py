"""Subprocess wrapper for LP_XMLConverter.

Uses the ``xml2libpart`` subcommand (alias ``x2l``) to convert a single XML
file to a ``.gsm`` library part. Verified against LP_XMLConverter 29.0.0.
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
    """Convert a single XML library-part file to a .gsm file.

    Parameters
    ----------
    xml_path:
        Path to the source ``.xml`` file.
    out_dir:
        Directory where the output ``.gsm`` will be written.
    lp_converter:
        Path to the ``LP_XMLConverter.exe`` binary.
    timeout:
        Subprocess timeout in seconds.

    Returns
    -------
    Path
        Path to the produced ``.gsm`` file.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    gsm_path = out_dir / f"{xml_path.stem}.gsm"
    # xml2libpart: single-file conversion (XML -> GSM)
    cmd = [str(lp_converter), "xml2libpart", str(xml_path), str(gsm_path)]

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise LPConverterError(f"LP_XMLConverter timeout ({timeout}s) for {xml_path.name}") from exc

    if result.returncode != 0:
        raise LPConverterError(
            f"LP_XMLConverter failed for {xml_path.name}: {result.stderr.strip()}"
        )

    if not gsm_path.exists():
        raise LPConverterError(f"LP_XMLConverter returned 0 but {gsm_path.name} missing")
    return gsm_path
