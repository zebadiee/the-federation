---
branch: 00-roots
role: factory
worm: true
status: locked
---

# Vault & Naming Standards

- **Folders:** lowercase kebab-case with numeric prefix for ordering (`00-roots/`, `01-blueprint/`).
- **Files:** lowercase kebab-case `.md`.
- **WORM records:** prefixed with ISO date (`YYYY-MM-DD-short-title.md`).
- **Links:** Use Obsidian `[[wikilinks]]` for cross-note references and explicit relative paths inside `CONTEXT.md` stage contracts.
- **Factory vs. Product:** Reusable rules live in `references/`; ephemeral drafts live in `output/`.