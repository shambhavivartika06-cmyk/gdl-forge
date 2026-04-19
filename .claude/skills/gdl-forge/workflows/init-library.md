# Workflow: init-library

Scaffold a new library directory.

## Steps

1. Ask user: library name (kebab-case), domain, norm basis.
2. Check `libraries/<name>/` doesn't exist. If it does, ask abort vs overwrite.
3. Read Brain pages for the domain (see references/brain-integration.md).
4. Propose systems.yaml content; show to user.
5. On approval, create:
   ```
   libraries/<name>/
   ├── systems.yaml          (approved content)
   ├── parts/.gitkeep
   ├── templates/.gitkeep
   ├── macros/.gitkeep
   └── rules.yaml            (`rules: []`)
   ```
6. Smoke-test: `gdl-forge render libraries/<name>/ --out .tmp/test` → "Rendered 0 parts".
7. Tell user: next step is `add-parts` workflow.

**Never commit** — user handles commits.
