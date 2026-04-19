# Architecture

gdl-forge has three layers and six pipeline stages.

## Layers

1. **Data model** — YAML + CSV files in `libraries/<name>/` describe the library declaratively
2. **Template layer** — Jinja2 `.gdl.j2` files turn each row into concrete GDL
3. **Generator** — Python code in `src/gdl_forge/` orchestrates the pipeline

See `datamodel-spec.md` and `template-syntax.md` for details.

## Pipeline

```
CSV + YAML ─▶ [1 Load] ─▶ [2 Validate] ─▶ [3 Render] ─▶ [4 Assemble XML] ─▶ [5 Convert] ─▶ [6 Package LCF]
                                                                                    │
                                                                             LP_XMLConverter
```

| Stage | Module | What |
|---|---|---|
| Load | `datamodel/loader.py` | Parse YAML+CSV → typed Library |
| Validate | `validation/validator.py` | Evaluate rules.yaml predicates |
| Render | `template/renderer.py` | Jinja2 render each part |
| Assemble XML | `generator/xml_writer.py` | Wrap in library-part XML |
| Convert | `xmlconverter/wrapper.py` | Shell to LP_XMLConverter |
| Package | `generator/packager.py` | Bundle .gsm → .lcf |

## Design principles

- **Framework generic / libraries specific** — no domain code in `src/`
- **Brain-backed** — library data traces to DEFT-Brain sources
- **Deterministic** — data + templates + git SHA → reproducible output
- **Validation before generation** — bad data never reaches .gsm stage
- **Structured rules** — predicates as data, no string-expression execution
