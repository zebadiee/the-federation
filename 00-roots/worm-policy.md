---
branch: 00-roots
role: factory
worm: true
status: locked
---

# WORM Policy (Write Once, Read Many)

## Protected Paths
- `00-roots/` — Read-only. Changes require explicit human override (`chmod 644` → edit → `chmod 444`).
- `01-blueprint/templates/` — Read-only factory templates.
- `04-worm-ledger/` — Append-only. Agents may **create new** timestamped files (`YYYY-MM-DD-slug.md`), never edit, rename, or delete existing ones.

## Frontmatter Contract
Every note created in The Federation must include:
```yaml
---
branch: <folder-name>
role: factory | product | catalog | worm-record
worm: true | false
status: draft | review | locked
---
```