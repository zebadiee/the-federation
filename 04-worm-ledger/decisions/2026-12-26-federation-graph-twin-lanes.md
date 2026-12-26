---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-26'
promoted-from: session COS chief-of-staff (ATHENA), 2026-12-26 18:21–20:35 UTC
---

# Federation Knowledge Graph deploy + Garlic-FT twin lanes opened

## Commits & deploys (verified raw)
- `zebadiee/arcade-vault-linux` @ **`c10cc44`** (PR #19) — `main`, clean, TALOS `~/arcade-vault-linux`; `git pull --ff-only` → "Already up to date".
- `federation_console.py` scp'd to ATLAS `~/workstation/bin/`, chmod +x; `systemctl --user restart federation-assist.service` → **active** (19:5x UTC).
- Skill `federation-knowledge-graph` installed both ATHENA dirs (`~/.hermes/skills/…` + `profiles/chief-of-staff/skills/…`), byte-identical; old `federation-spellbook` removed both dirs.

## Verification gates (fail-closed, all passed)
- Graph: 10 nodes online, 12 edges, WORM valid. UI: `TITLE_OK True / SVG_OK True / NO_SPELL_COPY True`.

## PS4-182 Garlic conduit (re-sealed)
- 3 stacked faults: settings-panel API hold → stale web-chat thread (full quit+relaunch required; restart proven by log uptime) → key drift.
- Key truth = FTP `/data/garlic_api_key.txt`; re-pinned 3 paths (ps4-llama, pi models.json, `arcade-vault/garlic_api_key.txt` 0600 — graph lane). Never printed.
- Watcher auto-seal **19:13:25Z** — `rc=0, Node ID: PS4-182 | Model: Garlic | Home: MAD-Labs (Confirmed)`.

## Permanent code-build allow
- **`builder_allow.json`** (builder-allow/1: 6 permanent verb-groups, 6 Tier-1 never-lines) canonical at **ATLAS `~/workstation/bin/`**.

## Tailnet ACL (operator-published, Tier-1)
- Two rules widened to carry `tcp:8096 tcp:8097` → TALOS: client rule (src `athena-ip, iphone-ip`) + server-side rule (atlas).
- Diagnosis chain: `8095` OK / `8096-97` timeout, no host firewall → `journalctl -u tailscaled` on TALOS: `Drop: … no rules matched` → edit was DRAFT until explicit publish. Console Tests tab = verifier.

## Twin lanes live (20:30–20:32 UTC)
- `garlic-ft` (100.74.216.39:8096) **ONLINE** 200, 2.8 ms; `garlic-ft-engine` (:8097, Q4_K_M, TRAIN-DONE loss 0.57, 18.4 GB GGUF) **ONLINE** 200, 2.4 ms.
- Code-gen benchmark thinking-off: `finish=stop`, 133 tok / 1.29 s ≈ **100 tok/s** (MTP). Pitfall: engine defaults to THINKING — reasoning in `reasoning_content`, empty `content` unless `chat_template_kwargs:{"enable_thinking":false}`.
- Final health **20:32:13Z**: `HEALTHY True — 9 LLM lanes live, WORM chain verified (4 receipts), spec audit PASS` (was 6 at session start).
- WORM head: `bfc0846e…d34e4` (seq 4). Vault repo head at log time: `e4e6db9`.

## next_exact_step
Route PS4-complement code-build jobs through `builder_allow.json` verbs: generate on `garlic-ft-engine` (thinking-off) → TALOS A/B gate → FTP `/data` stage + SHA256 pull-back verify → resident-checker → WORM receipt; installs stay operator-TV-only.
