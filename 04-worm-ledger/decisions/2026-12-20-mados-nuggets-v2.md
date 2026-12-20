---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-20'
promoted-from: 03-operations/02-build/mados-workshop/shared/contract.md
---

# mados Workshop — Nugget-Ingest Contract (v2 draft)

Workshop blueprint for **mados** (Multi-Aspect Diagnostic and Observational System): the
nugget-ingest surface of the mad-labs workshop. `shared/contract.md` is the source of
truth; `backend/` (reference ingest API) and `frontend/` (reference browse/curate UI)
implement it. Drafted 2026-12-19 from four live schemas probed on the federation.

## 1. Why v2 — the drift this contract ends

Four schemas currently describe the same nugget across three nodes, with no shared
authority and no single ingest boundary:

| Live artifact | Location | Schema today |
| :--- | :--- | :--- |
| `nuggets.json` | ATLAS `~/declanos/srv/nuggets/nuggets.json` | `mados.nuggets.v1` — 5 fields of provenance, `authority: NONE` |
| Collated intake JSON | HERMES `~/MAD_LABS/intake/COLLATE-MADOS-MADLABS-001/*.json` | rich: `provenance_chain` + receipt SHAs + `mados` verdict + lifecycle |
| MADOS report | HERMES `~/HERMES/ATHENA/mados/schema.json` | draft-07: `report_id`/`timestamp`/`event_type`/`data` |
| Workshop built units | ATLAS `~/declanos/srv/workshop/built/*/manifest.json` | `spec_id`/`unit_role`/`rmg1_verified`/`authority: ADVISORY` |

v1 is content-addressed but provenance-poor; the HERMES intake schema is provenance-rich
but node-local. v2 = the union, fail-closed, with one ingest boundary.

## 2. Unified nugget schema — `mados.nuggets.v2`

Content-addressed identity, provenance required, lifecycle explicit. Field table:

| Field | Type | Rule |
| :--- | :--- | :--- |
| `schema` | string | literal `mados.nuggets.v2` |
| `id` | string | `nugget-<sha256[:10]>` — derived, never free-form |
| `sha256` | string | 64-hex lowercase, **required**; identity anchor |
| `channel` | enum | `github` \| `youtube` \| `reddit` \| `web` \| `internal` |
| `title` | string | human label |
| `source` | object | `{url?, native_id?, canonical_path?, receipts?}` — at least one locator |
| `provenance` | object | `{acquisition?: {campaign, phase, run, host, storage_tier}, collation?: {collation_id, entry_id, manifest_sha256}}` — may be `null` only with `authority: NONE` |
| `priority` | enum | `TIER_1_UTILITY` \| `TIER_2_DISCOVERY` |
| `relevance_score` | number 0–1 | advisory only; never a gate |
| `build_suggestion` | string | free text |
| `lifecycle` | enum | `TRIAGED` → `EVIDENCE_PENDING` → `ASSESSED` → `MADOS_CANDIDATE` |
| `verdict` | object | `{disposition, raw_decision, score, semantic_id, note}` — recorded for audit; PASS ≠ PROMOTION |
| `authority` | enum | `NONE` \| `ADVISORY` \| `OPERATOR` — only `OPERATOR` may promote |
| `intaked_at` | string | ISO-8601 UTC |

Invariants (fail-closed, all enforced server-side):

1. `id` MUST equal `nugget-` + first 10 hex of `sha256`. Mismatch → 422.
2. `sha256` is required and must verify against the ingested payload when one is supplied; mismatch → 409.
3. No `provenance` block ⇒ `authority` MUST be `NONE` (v1 parity: ungoverned intake is allowed, but it is labelled).
4. `verdict` may be recorded but NEVER changes `lifecycle` by itself — transitions are explicit operator actions (churn-queue semantics: `DISCOVERED → SCAVENGED → INSPECTED → STAGED → APPROVED/DECLINED`).
5. `no_production_route` / `no_promotion` / `no_admission` / `source_spool_mutated` from the HERMES intake schema are preserved verbatim when present (sandbox jurisdiction flag).

## 3. Ingest API contract (implemented by `backend/server.py`)

Base path `/v1`. All responses JSON; all validation errors 422 with `{error, field}`.

| Method | Path | Contract |
| :--- | :--- | :--- |
| POST | `/v1/nuggets` | Validate single nugget against §2; store content-addressed. 201 `{id}` |
| POST | `/v1/nuggets/batch` | Array ≤ 500; all-or-nothing — any invalid entry rejects the batch (422 with first failing index) |
| GET | `/v1/nuggets` | List; filters `?channel=&lifecycle=&authority=` |
| GET | `/v1/nuggets/{id}` | Fetch by content-addressed id |
| PATCH | `/v1/nuggets/{id}/lifecycle` | Explicit transition; requires `authority: OPERATOR` on the stored record, else 403 |

Store: append-only JSONL ledger + derived `nuggets.json` view (v1-compatible export,
`schema: mados.nuggets.v1` downgrade for the existing ATLAS consumers).

## 4. Boundaries

- **Not a trainer.** Local inference is not learning (HERMES intake `intended_use`).
- **Not auto-promoting.** STAGED never becomes installed without an explicit operator decision line; ledger promotion goes through `fed promote` into `04-worm-ledger/` (append-only, 444).
- **Not the churn queue.** `churn_queue.json` on HERMES remains the governance truth for tool synthesis; mados ingests *nuggets* (candidates), and verdicts are mirrored, never dual-owned.

## 5. Reference implementations

- `../backend/server.py` — FastAPI, §3 exactly; validation is the §2 table enforced in code.
- `../frontend/index.html` — read-only browse/curate view over §3 GET endpoints.