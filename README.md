# gdl-forge

Parametric Archicad GDL library generator from YAML + CSV data models.

## What it does

Given a directory of system definitions (YAML), variant matrices (CSV), and Jinja2 GDL templates, gdl-forge produces compiled Archicad library parts (`.gsm`) — optionally bundled into a library container file (`.lcf`).

Think "webpack for GDL libraries."

## Quickstart

```bash
git clone git@github.com:DaviiiiiDave/gdl-forge.git
cd gdl-forge
python -m venv .venv
source .venv/Scripts/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Hello-world example
gdl-forge build libraries/hello-world/ --out dist/

# Abwasser-DACH pilot library (HT/KG/SML, DIN 1986-100)
gdl-forge validate libraries/abwasser-dach/
gdl-forge build libraries/abwasser-dach/ --lcf abwasser-dach --out dist/
```

## Requirements

- Python ≥ 3.11
- Archicad ≥ 27 (for `LP_XMLConverter.exe`)
- Windows or macOS

Set the LP_XMLConverter path via env:
```bash
export GDL_FORGE_LP_XMLCONVERTER="/path/to/LP_XMLConverter.exe"
```

## Documentation

- [Architecture](docs/architecture.md)
- [Data model spec](docs/datamodel-spec.md)
- [Template syntax](docs/template-syntax.md)
- [CLI reference](docs/cli-reference.md)

## Claude-Code integration

The repo ships a `.claude/skills/gdl-forge/` skill for Brain-backed library editing. Invoke with `/gdl-forge` inside Claude Code.

## License

MIT — see LICENSE.
