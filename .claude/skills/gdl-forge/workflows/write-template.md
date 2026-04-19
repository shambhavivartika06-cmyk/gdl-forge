# Workflow: write-template

Synthesize or edit a .gdl.j2 template.

## Steps

1. Identify the typ (Bogen/Abzweig/Rohr/Doppelabzweig/...) and target system(s).

2. **Read Archicad-Brain GDL references:**
   - `wiki/concepts/GDL_3D_Bodies.md` — shape commands
   - `wiki/concepts/GDL_Attributes.md` — material/pen
   - `wiki/concepts/GDL_2D_Elements.md` — if 2D-Script or HOTSPOT2 needed

3. Look at existing templates for style.

4. **Draft template** with conventions:
   - Header comment block (system, DN, winkel, norm)
   - `MATERIAL "{{ system_material }}"`
   - `| si_meter` for metric derivations
   - Balanced ADD/DEL

5. Show draft to user. Get approval/edits.

6. Write to `libraries/<name>/templates/<typ>.gdl.j2`.

7. **Smoke-test** — render one existing part of that typ:
   ```bash
   gdl-forge render libraries/<name>/ --out .tmp/smoke
   cat .tmp/smoke/<file>.gdl
   ```

8. If golden files exist: warn user that golden tests will fail until `--update-golden`. Never auto-update.

## Rules

- Never write GDL that isn't grounded in a Brain reference
- Every `{{ var }}` must resolve to a known field
- Keep templates short — split into macros if > 60 lines