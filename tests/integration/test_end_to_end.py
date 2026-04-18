"""End-to-end walking skeleton test (skipped without LP_XMLConverter)."""

from pathlib import Path

import pytest

from gdl_forge.config import LPConverterNotFoundError, resolve_lp_converter
from gdl_forge.generator.orchestrator import build_library


def _has_lp() -> bool:
    try:
        resolve_lp_converter()
        return True
    except LPConverterNotFoundError:
        return False


pytestmark = pytest.mark.skipif(not _has_lp(), reason="LP_XMLConverter not installed")


def test_hello_world_produces_gsm(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[2]
    library_dir = repo_root / "libraries" / "hello-world"
    out_dir = tmp_path / "dist"

    results = build_library(library_dir, out_dir)

    assert len(results.succeeded) == 1
    gsm = results.succeeded[0]
    assert gsm.exists()
    assert gsm.suffix == ".gsm"
    assert gsm.stat().st_size > 0
