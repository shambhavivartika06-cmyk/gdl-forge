# CLI Reference

The `gdl-forge` command-line interface. Run any command with `--help` for inline detail.

## `gdl-forge build <library_path>`

Full pipeline: validate → render → xml → convert → optionally LCF.

| Flag | Description |
|---|---|
| `--out PATH`, `-o` | Output dir (default: `dist`) |
| `--lcf NAME` | Bundle into `out/NAME.lcf` |
| `--skip-validation` | Skip validation (use sparingly) |

## `gdl-forge validate <library_path>`

Stages 1-2 only. Exit 0 = all valid, 1 = errors present.

## `gdl-forge render <library_path>`

Render 3D scripts to `.gdl` text files. No `.gsm`.

| Flag | Description |
|---|---|
| `--out PATH`, `-o` | Output (default: `.tmp/rendered`) |

## `gdl-forge test <library_path>`

Run golden-file tests.

## Environment variables

- `GDL_FORGE_LP_XMLCONVERTER` — absolute path to `LP_XMLConverter.exe`
