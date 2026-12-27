---
branch: trunk
role: catalog
worm: false
status: active
---

# The Federation

Local-first Obsidian + ICM (Interpretable Context Methodology) workspace for the DeclanOS federation — plain Markdown, YAML frontmatter, and `chmod 444` WORM locks. Branch: `trunk`.

## Structure

| Folder | Role | Mutability | When to enter |
| :--- | :--- | :--- | :--- |
| `00-roots/` | Invariants, charter, WORM policies, standards | WORM (444) | Global rules or definitions |
| `01-blueprint/` | Obsidian templates & `moc-federation.md` | WORM | Creating notes / checking schema |
| `02-command/` | Strategy, planning, active directives | Mutable (`output/`) | Direction and cross-branch priorities |
| `03-operations/` | Sequential ICM execution pipelines | Mutable (`output/`) | Multi-stage execution (`01-` → `02-` → `03-`) |
| `04-worm-ledger/` | Finalized ADRs & snapshots | Append-only WORM | Recording decisions, promoting final outputs |

## Rules (enforced by convention + `fed verify`)
- **WORM:** `00-roots/` and `04-worm-ledger/` are write-once. Ledger entries are `YYYY-MM-DD-slug.md`, created only via `fed promote` (rewrites frontmatter to `worm-record/locked`, chmod 444). Never edit, rename, or delete existing entries — a wrong sealed claim is superseded by a corrective entry, never edited.
- **Frontmatter contract** on every note: `branch`, `role` (factory|product|catalog|worm-record), `worm`, `status` (draft|review|locked).
- **ICM gate:** read root `AGENTS.md` → `CONTEXT.md` → `00-roots/worm-policy.md` → target branch `CONTEXT.md` before any write.
- git does not preserve the read-only bit; `fed sync` re-applies 444 after pull.

## Tooling — `fed`
CLI + Textual TUI in `_tools/fed/` (install: `uv tool install -e _tools/fed`; from Hermes sessions run `env -u PYTHONPATH fed …`).
- `fed status` — git state, note counts, WORM 444 audit
- `fed new <branch> <slug>` — scaffold contract frontmatter (refuses WORM dirs)
- `fed promote <file>` — move draft → `04-worm-ledger/decisions/`, lock 444
- `fed verify` — frontmatter contract, broken wikilinks, WORM mode drift
- `fed sync` — pull --rebase → re-apply 444 → push (push is Tier-1: operator sign-off required)

## Recent ledger
- `2026-12-27-federation-hardening-and-vision.md` — SSH hardening close-out (named-user Tailscale grants, forwarding dead on all 5 nodes), fedengine 8/8 incl. `garlic_liveness`, Garlic memory deploy, ENOCH-1 vision live (CPU mmproj)
- `2026-12-26-federation-graph-twin-lanes.md` — federation graph deploy, garlic-ft twin lanes opened (9/9)
- `2026-12-20-mados-nuggets-v2.md` — mados nugget-ingest contract v2
