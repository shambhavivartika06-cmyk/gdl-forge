# Workflow: add-parts

Append rows to parts/*.csv based on user intent + Brain data.

## Steps

1. **Parse user request** — extract target library, typ, system, constraints.
   Example: "add all DN 150 SML bögen in flat angles"
   → library: abwasser-dach, typ: Bogen, system: SML, dn_haupt: 150, winkel ∈ {15, 30, 45}.

2. **Read Brain:**
   - System details (DN range, material) from system-specific page
   - Angle validity from `abwasser-formstueck-katalog.md`
   - Cite specific paragraphs

3. **Check existing CSV** for duplicates.

4. **Generate proposed rows** in a code block. Cite Brain source.

5. **Ask for approval** via `AskUserQuestion`:
   - Approve → append
   - Edit → user says what to change, regenerate
   - Cancel → abort

6. **Append with `Edit`** (preserve trailing newline).

7. **Run validation** immediately:
   ```bash
   gdl-forge validate libraries/<name>/
   ```
   Report result.

## Rules

- Never add rows that the Brain says are out of sortiment
- Never add rows that violate `rules.yaml`
- Never overwrite existing rows
- Always cite source
