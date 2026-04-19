# Data Model Spec

How a gdl-forge library is structured on disk, and what every field means. Read this before authoring a new library or extending an existing one.

Every library has:

```
libraries/<name>/
├── systems.yaml
├── parts/*.csv
├── templates/*.gdl.j2
├── macros/*.gdl.j2        (optional)
└── rules.yaml
```

## systems.yaml

```yaml
library:
  name: <identifier>
  version: <semver>
  norm-basis: <norm reference>
  language: de | en

systems:
  <SystemName>:
    material: <string>
    color: <string>
    dn_reihe: [<int>, ...]
    norm: <product norm>
```

Extra keys are preserved on the System model.

## parts/*.csv

Required columns: `system`, `typ`, `dn_haupt`, `winkel` (any may be blank).
Optional: `dn_abzweig`, `laenge_mm`, `sohle`, `einbaulage`, `norm_ref`.

Filename convention: plural lowercase per typ (`boegen.csv`, `rohre.csv`).

## rules.yaml (structured predicates — no strings-as-code)

```yaml
rules:
  - id: <kebab-identifier>
    when: <predicate>
    assert: <predicate>
    norm: "<citation>"
    level: error | warning
```

A predicate is either:
- **Leaf:** `{field: <name>, <op>: <value>}` — operators: `equals`, `not_equals`, `lt`, `lte`, `gt`, `gte`, `in`, `not_in`, `is_null`
- **Combinator:** `{all: [preds]}`, `{any: [preds]}`, `{not: pred}`

Example:
```yaml
- id: liegend-max-45
  when:
    all:
      - field: einbaulage
        equals: liegend
      - field: typ
        equals: Bogen
  assert:
    field: winkel
    lte: 45
  norm: "DIN 1986-100:2016-12 §8.2.3"
  level: error
```

## Template variables

Available in `.gdl.j2`:
- `system_name`, `system_material`, `system_color`
- `typ`
- `dn_haupt`, `dn_abzweig`, `winkel`, `laenge_mm`, `sohle`, `einbaulage`, `norm_ref`

## Custom filters

- `| gdl_number` — dot decimal (never comma)
- `| si_meter` — mm → m (GDL uses metres)
