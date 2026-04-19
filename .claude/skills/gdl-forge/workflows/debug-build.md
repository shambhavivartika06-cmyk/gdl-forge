# Workflow: debug-build

Diagnose a failing `gdl-forge build`.

## Steps

1. Read the error output exactly. Don't guess.

2. Classify:
   - Validation error (`FAIL N errors`) → "Validation errors"
   - Template error (`undefined`, `TemplateRenderError`) → "Template errors"
   - Converter error (`LPConverterError`) → "Converter errors"
   - Missing file → "Missing files"

## Validation errors

3a. Show the failing rule + offending part. Quote the norm.
4a. Ask: fix part or relax rule?
   - Fix part → use add-parts variant
   - Relax rule → requires explicit justification

## Template errors

3b. The error names template + line. Open, locate variable.
4b. Check: is variable in systems.yaml or CSV? Spelling? Renamed column?
5b. Show diff, ask approval, edit.

## Converter errors

3c. Check the generated `.xml` (`out/.tmp/xml/<name>.xml`). Open it.
4c. Common causes:
   - Empty `<Script>` — template produced no output
   - Non-UTF8 chars
   - Unescaped XML specials in GDL comments
   - Wrong root element — may need `<LibraryPart>` instead of `<Symbol>` on some Archicad versions

5c. Fix template, re-render that one part to verify.

## Missing files

3d. Missing template for a typ → either write-template workflow or remove CSV rows.

## Rules

- Never edit without diff + approval
- Never commit automatically
- Framework bugs (error in `src/gdl_forge/`) — tell user, suggest filing an issue