"""Bundle compiled .gsm files into a .lcf via LP_XMLConverter.

LP_XMLConverter syntax (verified against AC 29 build 3200):
    createcontainer LCF [-compress level] LIBRARY_FOLDER [...]
"""

from __future__ import annotations

import subprocess
from pathlib import Path


class PackagerError(RuntimeError):
    pass


def package_lcf(
    gsm_dir: Path,
    out_lcf: Path,
    *,
    lp_converter: Path,
    timeout: int = 120,
) -> Path:
    out_lcf.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(lp_converter), "createcontainer", str(out_lcf), str(gsm_dir)]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise PackagerError(f"LCF packaging timed out after {timeout}s") from exc
    if result.returncode != 0:
        raise PackagerError(f"LCF packaging failed: {result.stderr.strip()}")
    if not out_lcf.exists():
        raise PackagerError(f"{out_lcf.name} not produced despite exit 0")
    return out_lcf
