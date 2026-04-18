"""Test LP_XMLConverter path resolution."""

from pathlib import Path

import pytest

from gdl_forge.config import (
    LPConverterNotFoundError,
    resolve_lp_converter,
)


def test_explicit_path_wins(tmp_path: Path) -> None:
    exe = tmp_path / "fake_lp.exe"
    exe.touch()
    assert resolve_lp_converter(explicit=exe) == exe


def test_raises_when_missing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("GDL_FORGE_LP_XMLCONVERTER", raising=False)
    with pytest.raises(LPConverterNotFoundError):
        resolve_lp_converter(explicit=None, search_default_paths=False)


def test_env_var_used(tmp_path: Path, monkeypatch) -> None:
    exe = tmp_path / "env_lp.exe"
    exe.touch()
    monkeypatch.setenv("GDL_FORGE_LP_XMLCONVERTER", str(exe))
    assert resolve_lp_converter(explicit=None, search_default_paths=False) == exe


def test_explicit_overrides_env(tmp_path: Path, monkeypatch) -> None:
    env_exe = tmp_path / "env_lp.exe"
    env_exe.touch()
    explicit_exe = tmp_path / "explicit_lp.exe"
    explicit_exe.touch()
    monkeypatch.setenv("GDL_FORGE_LP_XMLCONVERTER", str(env_exe))
    assert resolve_lp_converter(explicit=explicit_exe) == explicit_exe
