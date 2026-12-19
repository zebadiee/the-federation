---
branch: 03-operations
role: catalog
worm: false
status: active
---

# 03-operations — Execution Pipelines

Sequential ICM pipelines for multi-stage work. Enter stages in order: `01-` → `02-` → `03-`.

## Routing

| Stage | Role | Mutability | When to Enter |
| :--- | :--- | :--- | :--- |
| `01-research/` | Gather and validate inputs | Active | Start of any pipeline run |
| `02-build/` | Produce the artifact or change | Active | After research inputs are complete |
| `03-ship/` | Verify, hand off, and promote | Active | After the build is verified |

## Rules
- Each stage keeps its working output local; only finalized results are promoted.
- Record durable decisions in `../04-worm-ledger/` as new dated files (never edit existing ones).
- Respect `../00-roots/worm-policy.md` before any write.
