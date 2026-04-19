# Workflow: sync-rules

Copy DIN rules from an Architecture-Brain wiki page into rules.yaml (structured predicate form).

## Steps

1. Ask which Brain page to sync (default: formstück-katalog).

2. Read the Brain page. Focus on "Regelaufbau / Anforderungen" or similar.

3. **Convert each Brain rule to structured predicate form** (see references/datamodel-schema.md):
   - "Grund-/Sammelleitungen nur Bögen ≤ 45°" becomes
   ```yaml
   - id: liegend-bogen-max-45
     when:
       all:
         - field: einbaulage
           equals: liegend
         - field: typ
           equals: Bogen
     assert:
       field: winkel
       lte: 45
     norm: "<Brain citation with paragraph>"
     level: error
   ```

4. Read existing rules.yaml, skip rules already present (match by `id`).

5. Present all new rules in one YAML block for user review.

6. After approval, use `Edit` to append.

7. Run `gdl-forge validate libraries/<name>/`. If new violations appear, ask user whether to adjust parts or relax rules.

## Rules

- Never silently skip a Brain rule — either convert or ask user why
- Every rule cites its source paragraph
- Never invent rules not in the Brain
- Predicates only (no string expressions)
