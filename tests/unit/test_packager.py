"""Test LCF packaging."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from gdl_forge.generator.packager import PackagerError, package_lcf


def test_package_lcf_succeeds(tmp_path: Path) -> None:
    gsm_dir = tmp_path / "gsm"
    gsm_dir.mkdir()
    (gsm_dir / "a.gsm").write_bytes(b"A")
    out_lcf = tmp_path / "lib.lcf"

    with patch("gdl_forge.generator.packager.subprocess.run") as mock_run:
        def fake(*args, **kwargs):
            out_lcf.write_bytes(b"LCF")
            return MagicMock(returncode=0, stdout="", stderr="")
        mock_run.side_effect = fake

        package_lcf(gsm_dir, out_lcf, lp_converter=Path("fake_lp.exe"))

    assert out_lcf.exists()


def test_package_lcf_argument_order(tmp_path: Path) -> None:
    """LP_XMLConverter expects: createcontainer LCF FOLDER (not FOLDER LCF)."""
    gsm_dir = tmp_path / "gsm"
    gsm_dir.mkdir()
    out_lcf = tmp_path / "lib.lcf"

    with patch("gdl_forge.generator.packager.subprocess.run") as mock_run:
        def fake(*args, **kwargs):
            out_lcf.write_bytes(b"LCF")
            return MagicMock(returncode=0, stdout="", stderr="")
        mock_run.side_effect = fake

        package_lcf(gsm_dir, out_lcf, lp_converter=Path("fake_lp.exe"))

    cmd = mock_run.call_args.args[0]
    assert cmd[1] == "createcontainer"
    assert cmd[2] == str(out_lcf), f"LCF must be 3rd arg, got {cmd[2]}"
    assert cmd[3] == str(gsm_dir), f"folder must be 4th arg, got {cmd[3]}"


def test_package_lcf_failure(tmp_path: Path) -> None:
    gsm_dir = tmp_path / "gsm"
    gsm_dir.mkdir()
    (gsm_dir / "a.gsm").write_bytes(b"A")
    out_lcf = tmp_path / "lib.lcf"

    with patch("gdl_forge.generator.packager.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="bad")
        with pytest.raises(PackagerError):
            package_lcf(gsm_dir, out_lcf, lp_converter=Path("fake_lp.exe"))
