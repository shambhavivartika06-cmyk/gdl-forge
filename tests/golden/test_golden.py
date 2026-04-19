"""Golden-file tests: rendered GDL compared to committed snapshots."""

from pathlib import Path

import pytest

from gdl_forge.datamodel.loader import load_library
from gdl_forge.template.renderer import render_template

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLDEN_DIR = Path(__file__).parent


@pytest.fixture
def update_golden(request) -> bool:
    return request.config.getoption("--update-golden")


def _render_all(library_dir: Path) -> dict[str, str]:
    library = load_library(library_dir)
    templates_dir = library_dir / "templates"
    rendered: dict[str, str] = {}
    for part in library.parts:
        template_path = templates_dir / f"{part.typ.lower()}.gdl.j2"
        system = library.systems[part.system]
        bits = [part.system, part.typ]
        if part.dn_haupt is not None:
            bits.append(f"DN{part.dn_haupt}")
        if part.dn_abzweig is not None:
            bits.append(f"DN{part.dn_abzweig}")
        if part.winkel is not None:
            wk = part.winkel
            bits.append(f"{int(wk)}deg" if wk.is_integer() else f"{wk}deg")
        if part.laenge_mm is not None:
            bits.append(f"L{part.laenge_mm}")
        if part.sohle is not None:
            bits.append(part.sohle)
        if part.einbaulage is not None:
            bits.append(part.einbaulage)
        key = "_".join(bits)
        if key in rendered:
            raise ValueError(f"golden key collision: {key}")
        rendered[key] = render_template(template_path, part=part, system=system)
    return rendered


def _compare(library_name: str, update: bool) -> None:
    library_dir = REPO_ROOT / "libraries" / library_name
    golden_dir = GOLDEN_DIR / library_name
    golden_dir.mkdir(exist_ok=True)

    rendered = _render_all(library_dir)
    failures: list[str] = []
    for key, output in rendered.items():
        golden_file = golden_dir / f"{key}.gdl"
        if update or not golden_file.exists():
            golden_file.write_text(output, encoding="utf-8")
            continue
        expected = golden_file.read_text(encoding="utf-8")
        if output != expected:
            failures.append(f"{key}:\n--- expected\n{expected}\n+++ actual\n{output}\n")
    if failures:
        pytest.fail("Golden mismatch:\n" + "\n".join(failures))


def test_hello_world_golden(update_golden: bool) -> None:
    _compare("hello-world", update_golden)


def test_abwasser_dach_golden(update_golden: bool) -> None:
    _compare("abwasser-dach", update_golden)
