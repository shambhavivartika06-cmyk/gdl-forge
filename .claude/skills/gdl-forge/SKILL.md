---
name: gdl-forge
description: Use when adding/editing GDL library data models, templates, or rules in a gdl-forge project — supports init-library, add-parts (Brain-driven), sync-rules, write-template, debug-build workflows.
---

# gdl-forge Skill

Maintain GDL library data models, templates, and validation rules. **Does not generate .gsm directly** — the CLI does that deterministically. Pulls from DEFT-Brain (Archicad-Brain for GDL, Architecture-Brain for domain rules) to suggest edits, always requiring user approval before writing.

## When to use

- Adding new parts to a library ("add DN 160 Silent-PP bögen")
- Syncing DIN rules from the Brain into rules.yaml
- Writing or editing a GDL template
- Diagnosing a build failure
- Scaffolding a new library

## Workflows

Read only the one relevant to the user request:

- [init-library](workflows/init-library.md) — Scaffold new library directory
- [add-parts](workflows/add-parts.md) — Append rows to parts/*.csv with Brain lookup
- [sync-rules](workflows/sync-rules.md) — Copy DIN rules from Brain into rules.yaml (structured predicate form)
- [write-template](workflows/write-template.md) — Synthesize a .gdl.j2 from Brain references
- [debug-build](workflows/debug-build.md) — Diagnose a failed build

## References

- [brain-integration](references/brain-integration.md) — Locating + reading the two Brains
- [datamodel-schema](references/datamodel-schema.md) — systems.yaml + parts/*.csv + rules.yaml schema
- [template-patterns](references/template-patterns.md) — Jinja2-GDL patterns and filters
- [cli-reference](references/cli-reference.md) — gdl-forge CLI commands

## Golden rules

1. **Brain-first** — Read the relevant Brain page before making domain decisions. Cite with file path and section.
2. **Approval before write** — Use `AskUserQuestion` for every mutation.
3. **No auto-commit** — The user decides when/what to commit.
4. **No Blackbox** — Every rule citation names its Brain source.
