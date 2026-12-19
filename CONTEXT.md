---
branch: trunk
role: catalog
worm: false
status: active
---

# The Federation — Routing Map

| Folder | Role | Mutability | When to Enter |
| :--- | :--- | :--- | :--- |
| `00-roots/` | Invariants, charter, WORM policies, standards | WORM (`chmod 444`) | When you need global rules or definitions |
| `01-blueprint/` | Obsidian templates & `moc-federation.md` | WORM | When creating new notes or checking schema |
| `02-command/` | Strategy, planning, active directives | Mutable (`output/`) | When setting direction or cross-branch priorities |
| `03-operations/` | Sequential ICM execution pipelines | Mutable (`output/`) | When executing multi-stage work (`01-` → `02-` → `03-`) |
| `04-worm-ledger/` | Finalized ADRs & snapshots | Append-only WORM | When recording decisions or promoting final outputs |