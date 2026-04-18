"""Test LP_XMLConverter subprocess wrapper."""

import subprocess as sp
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from gdl_forge.xmlconverter.wrapper import (
    LPConverterError,
    convert_xml_to_gsm,
)


def test_successful_conversion(tmp_path: Path) -> None:
    xml_path = tmp_path / "test.xml"
    xml_path.write_text("<dummy/>")
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    expected_gsm = out_dir / "test.gsm"

    with patch("gdl_forge.xmlconverter.wrapper.subprocess.run") as mock_run:
        def fake(*args, **kwargs):
            expected_gsm.write_bytes(b"GSM_BINARY")
            return MagicMock(returncode=0, stdout="", stderr="")
        mock_run.side_effect = fake

        result = convert_xml_to_gsm(xml_path, out_dir, lp_converter=Path("fake_lp.exe"))

    assert result == expected_gsm
    assert result.exists()


def test_conversion_failure_raises(tmp_path: Path) -> None:
    xml_path = tmp_path / "test.xml"
    xml_path.write_text("<dummy/>")
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    with patch("gdl_forge.xmlconverter.wrapper.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="Parse error")
        with pytest.raises(LPConverterError, match="Parse error"):
            convert_xml_to_gsm(xml_path, out_dir, lp_converter=Path("fake_lp.exe"))


def test_timeout_raises(tmp_path: Path) -> None:
    xml_path = tmp_path / "test.xml"
    xml_path.write_text("<dummy/>")
    out_dir = tmp_path / "out"
    out_dir.mkdir()

    with patch("gdl_forge.xmlconverter.wrapper.subprocess.run") as mock_run:
        mock_run.side_effect = sp.TimeoutExpired(cmd="fake", timeout=5)
        with pytest.raises(LPConverterError, match="timeout"):
            convert_xml_to_gsm(xml_path, out_dir, lp_converter=Path("fake_lp.exe"), timeout=5)
