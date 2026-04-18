"""Test CLI skeleton."""

from typer.testing import CliRunner

from gdl_forge.cli import app


def test_cli_help_exits_zero():
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    # With a single-command app, typer may show the subcommand usage directly
    assert result.stdout  # non-empty help output


def test_build_command_exists():
    runner = CliRunner()
    result = runner.invoke(app, ["build", "--help"])
    assert result.exit_code == 0
