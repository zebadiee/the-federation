---
branch: 01-blueprint
role: catalog
worm: false
status: active
---

# 01-blueprint — Templates & Blueprint

Home for reusable note schemas, Obsidian templates, and the federation map of content.

## Routing

| Path | Role | Mutability | When to Enter |
| :--- | :--- | :--- | :--- |
| `templates/` | Factory templates (read-only, `chmod 444`) | WORM | When creating a new note or checking schema |
| `moc-federation.md` | Map of Content for the vault | Active | When orienting or linking new branches |

## Rules
- Do not edit files in `templates/` without explicit human override (`chmod 644` → edit → `chmod 444`).
- Every note created from a template must satisfy the frontmatter contract in `../00-roots/worm-policy.md`.
- Keep blueprint content reusable; ephemeral drafts belong in `../02-command/output/`.
