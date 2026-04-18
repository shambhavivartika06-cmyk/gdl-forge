"""Top-level conftest — pytest hooks that must be globally available."""


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        help="Overwrite golden files with current output (for tests/golden/).",
    )
