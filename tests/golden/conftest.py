"""Conftest for golden tests — pytest_addoption must live in conftest.py."""


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        help="Overwrite golden files with current output.",
    )
