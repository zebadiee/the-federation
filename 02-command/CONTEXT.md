---
branch: 02-command
role: catalog
worm: false
status: active
---

# 02-command — Strategy & Directives

Cross-branch direction, planning artifacts, and active directives.

## Routing

| Path | Role | Mutability | When to Enter |
| :--- | :--- | :--- | :--- |
| `references/` | Reusable strategy references and stable directives | Active | When setting direction or checking priorities |
| `output/` | Ephemeral drafts and working outputs | Mutable | When drafting plans or proposals |

## Rules
- Prefer promoting durable decisions from `output/` to `../04-worm-ledger/` as a new dated file.
- Never overwrite existing files in `../04-worm-ledger/`.
- Load only the leaf files needed for the current task; do not pull in unrelated branches.
