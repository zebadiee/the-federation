---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/mc-conduit-live.md
---

# MC conduit live: lane-agent → Mission Control delivery, readback-verified

Seals the start-point record `2026-12-28-console-conduit-garlic-wrapper-start-point.md`
(sha `f80e4944…`, commit `dcfa041`). Its `next_exact_step` — "fix MC handoff → prove one card
lands and reads back → draft Stage A only" — is **satisfied** by this record.

## What is now true (verified 2026-12-28, ATLAS)

The permanent lane-agent → Mission Control card conduit is **live and readback-verified**:

- **17/17 cards delivered, 10/10 pending drained** via the sanctioned channel; readback proven
  via `GET /v2/vault/search` (10 cards) and `GET /v2/vault/read` of
  `2026-12-28-MKWV00009-STEP_FAIL_MP2.md`.
- Wiring shipped: `~/ps4_forensics.py` gained `_mc_base` (resolution order: env `MC_URL` →
  unit `ExecStart` → tailscale default; never localhost), `_mc_session_token`, `_mc_deliver`,
  `cmd_mc_drain`; `~/bin/ps4ctl` gained the **`mc-drain`** verb. Delivery state in
  `~/lane_agent/mc_state.json`; pre-change backups `*.bak-pre-mc-20261228`.
- `ps4ctl lane-status` reports `base=http://100.65.51.5:8090 (source: unit ExecStart)
  delivered=17 pending=0`.
- Forced stale-secret test degraded cleanly: token from the stale secret → 401 → card parked
  to pending without failing the run.
- Regression: `~/lane_synth/run_cases.sh` `SUITE-FAIL=0`; `vet` ×2 `PASS 85%`. No systemd unit
  restarted.

## Discovered truth about `:8090` (do not re-derive)

- `mission-control.service` runs `uvicorn api.main:app --host 100.65.51.5 --port 8090` from
  `/home/atlas/mission-control/backend`. **Tailscale-only bind** — no loopback listener:
  `curl 127.0.0.1:8090` → 000, `curl 100.65.51.5:8090` → 200. Any localhost assumption against
  `:8090` is dead on arrival.
- Auth is a **fail-closed `_founder_gate` middleware** (`api/main.py:453`). Most GETs/POSTs
  need a `cockpit_session` cookie = `b64(JSON{sub,iat,exp,jti,gen}).HMAC-SHA256(COCKPIT_SESSION_SECRET)`,
  8 h TTL, revocation via `~/.atlas-governance/session.generation`.
- The live secret lives **only** in the unit env drop-in
  `~/.config/systemd/user/mission-control.service.d/*.conf`. The file
  `~/.atlas-governance/session.secret` is **stale post-rotation** — tokens minted from it 401
  (proven). Trap: a naive reader grabs the wrong file.
- There is **no open card/event ingest endpoint**. `runtime_events.jsonl` is an in-process
  single-writer hash-chained ledger, GET-only (`api/main.py:209,367`). Node-contract
  `:9093 POST /api/federation/events` (`node_contract_server.py:512`) echoes `accepted:true`
  but **persists nothing** — a silent black hole. Sandbox `:8094` has `SANDBOX_READ_ONLY=1`
  and 403s consequential POSTs.
- The **sanctioned writable channel** is `POST /v2/vault/inbox` (`core_v2/router.py:340` →
  `core_v2/vault.py:127`), writing `.md` under `~/Documents/Obsidian Vault/agents/inbox/`,
  read back via `GET /v2/vault/read` / `GET /v2/vault/search`
  (`core_v2/router.py:325` / `core_v2/router.py:314`).

## Security note: the minting privilege and its blast radius

A trusted local client legitimately self-mints a short-lived (900 s) session token via
`atlas_session.issue_token("ps4-lane-agent", ttl=900)`, loading the drop-in secret
process-locally. This is a **privilege, not a free pass**, and the blast radius is named
honestly: **any local process on ATLAS that can read the unit env drop-in can mint a
gate-passing session token** for non-approval endpoints — i.e. MC reads and vault-inbox
writes under whatever `sub` it stamps.

Mitigations in force now:

- Short TTL on lane tokens (900 s vs 8 h default).
- Revocation via `~/.atlas-governance/session.generation` (bump invalidates all minted tokens).
- Approvals still require `sub==founder` **plus** CSRF **plus** HTTPS origin — a minted lane
  token cannot approve anything.

Open hardening options, recorded as **proposals, not done**:

1. A dedicated low-privilege minting helper owned by the lane agent (single audited path to a
   token, instead of any code that can read the drop-in).
2. Verify the drop-in's permission bits and move the secret out of a world-readable path if it
   is one.
3. Per-subject allowlists at the gate (`ps4-lane-agent` limited to vault-inbox write +
   specific reads).

No secret value appears in this record, in lane state, or in any commit.

## Next exact step

Draft the Stage A contract, and wire `mc-drain` / delivery state into operator-visible
surfaces.
