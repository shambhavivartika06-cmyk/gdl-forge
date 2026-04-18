"""Bundle compiled .gsm files into a .lcf via LP_XMLConverter.

Subcommand ``createcontainer`` is a placeholder - revise empirically when
we actually invoke the real binary (Task 17 or later).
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
    cmd = [str(lp_converter), "createcontainer", str(gsm_dir), str(out_lcf)]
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
