---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-27'
promoted-from: 03-operations/federation-hardening-and-vision.md
---

# Federation Hardening And Vision

Sealed session record — COS (chief-of-staff) thread, 2026-12-27, UTC stamps. Zero secrets: paths, hashes, receipts only.

## Scope
Federation SSH hardening close-out (Tailscale), Garlic agent memory deploy, fedengine probe repair + watchdog topology, LBP3 converter truth-correction, and ENOCH-1 multimodal (vision) enablement.

## Timeline (UTC)
- ~13:00 — HERMES local block landed (operator): scoped sudoers `/etc/sudoers.d/90-zebadiee-scoped` (0440, visudo-clean), `zebadiee-aegis` removed, `~/.ssh/federation-secrets.env` root:root 600 (zero consumers found). Operator decision: SSH keys stay as-is (sole-access model), no rotation; break-glass passwords deferred.
- ~13:31 — Tailscale SSH ACL published: `ssh` rules restricted to `atlas`/`zebadiee` (no `root`, no `*`); netmap `sshUsers` diff verified (root grants gone, tailscale-ssh enabled on all Linux nodes).
- ~13:35 — Reconciler phantom-loop killed: `substrate_server` infra-collector-remote.ts no longer blind-fires `sudo systemctl start docker` on HERMES (reconcile now `noop`); commit `7ea2e69`.
- ~13:40 — `TS_SSH_DISABLE_FORWARDING=1` systemd drop-ins applied on all 5 nodes (Tailworm mitigation, tailscaled ≥1.104.2). Verified behaviorally: `-L` forward rejected (`administratively prohibited`), `-A` agent rejected (`SSH_AUTH_SOCK` absent), root SSH dead everywhere, normal zebadiee/atlas logins + fedengine lateral path green.
- 13:36–13:38 — Garlic persistent memory redeployed: `/data/garlic/LESSONS.md` 5,160→6,533 B (cap 9,000), byte-identical pull-back sha round-trip, original preserved as on-console `.bak`. Cold retention proof: 9B cited new LBP3 specimen-jar doctrine verbatim. Dead-shell job rule codified into lessons.
- ~13:43 — LBP3 converter truth corrected: chain was NOT dead — `CONVERT-DONE ok=160 fail=433 missing=0` completed 2026-12-24T22:00; corpus 34,947 JSONs. Idempotent re-arm skip pass (9 s, detached) re-verified. The "died Dec-25 / .np.dat" story was a context-compaction artifact — killed at the source.
- 13:44:36 — fedengine-monitor (HADES, systemd timer ~30 s) probes fixed: `talos_http` → llama `100.74.216.39:8095/health` relayed via ATLAS (direct ACL-blocked by design); `enoch_model_via_hermes` → direct `100.70.245.90:8080` (tunnel never needed). Cycle 2026-12-27T13:44:36Z: `overall: OK`, 7/7.
- ~13:58 — Watchdog topology sealed: no orphan nohup garlic-watcher; `garlic_liveness` added as CORE check in fedengine-monitor (direct LAN probe of PS4 :8080) → 8/8 OK from 13:59:13Z. ATLAS re-arms: `ps4_rest_monitor.sh` resident (pid 311755); `garlic_workloop.py` drained queue `LOOP-END done=7 failed=0` (queue-drain driver, exits by design).
- 14:04 — Vision staging (ENOCH-1): `mmproj-Qwen3.8-Flash-Next-BF16.gguf` 907,543,008 B exact from ISTA-DASLab GSQ-RCO repo, GGUF v3 magic, sha256 `b1a82259702816a5…`; discovered identical shared copy already at `/enoch/strata-data/models/` (staged Dec-26) — fresh dup removed. VRAM math: RTX 3090 22,842/24,576 MiB used with `--vram-reserve-mib 1500` → GPU offload impossible → `gpu: false` CPU projector (16 threads), vendor-proven pattern from `strata-unsloth-ud-q4_k_xl.json`.
- ~14:15 — Vision applied + proven: `strata-iq3_s.json` gained `--vision` + vision block (`exe: engine-cuda12/strata-vision`); `enoch-strata` restarted; `/health` advertises `images: true`; cold proof on cached screenshot via tandem proxy :8089 — correct semantic description (macOS desktop, Tailscale Settings, exact checkbox states, on-screen timestamp), 8.4 s, zero think-leak. `.pre-vision.bak` config rollback in place.

## Corrections & decisions
- `#6 colab-mcp` closed as already-fixed: ATLAS `~/.gemini/config/mcp_config.json` already carried absolute `/home/atlas/.local/bin/uvx`; live boot proved `Starting MCP server 'ColabMCP'` — screenshot error was a stale session echo.
- LiteParse: the months-old npm install was shipped broken (ESM/CJS bug); replaced with working `lit` 2.26.0 via uv tool — OCR path now live on ATHENA.
- Operator standing: never firmware-update PS4 (9.60 one-way); payload-level rollback ladder unchanged.

## next_exact_step
Operator manual sweep: `passwd` on each seat HERMES → ATLAS → HADES → ENOCH-1 → TALOS (one per terminal, nothing pasted); COS confirms shadow-hash flips per node. Optional follow-on: TALOS qwen3.5-9b projector (separate llama-server recipe, VRAM headroom check first).
