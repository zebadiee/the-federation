---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/lane-cross-talk-agent.md
---

# Lane Cross Talk Agent

## What it is
A deterministic, in-tool "lane agent" living inside the existing PS4 console tooling on ATLAS —
verbs `watch`, `correlate`, `lane-status` added to `~/bin/ps4ctl` + `~/ps4_forensics.py`
(extended, not forked; sealed consent lineage: 2026-12-28-console-forensics-tooling-consent).
It watches console evidence (`/data/MKWPROBE/`, `/data/sce_coredumps/`, installed tiles), joins
each observation against the build/gate side (staged pkg sha256, saved `ps4ctl vet` gate report
`VERDICT:`/`CONFIDENCE:`, embedded eboot identity + SELF-tail segment + `sysites.py` scan +
declared output paths), classifies into a CLOSED taxonomy, and publishes a **proposal** card to
`~/lane_agent/decisions.jsonl` plus a Mission Control handoff, so evidence moves between lanes
without a human carrier.

## Verbs (exact)
- `ps4ctl watch --once` | `ps4ctl watch --cycle <secs> --max <N> [--targets tid,…]` — bounded,
  operator-started observation loop. Per sample: MLSD (NLST+SIZE+MDTM fallback) of `/data/MKWPROBE/`
  and `/data/sce_coredumps/` + installed-tile list; RETR+sha256 probe files ≤256 KiB (bigger loader
  debris size-recorded, `sha_note` says so). One JSON observation per change appended to
  `~/lane_agent/observations.jsonl` (never overwritten; UTC ts + sample hash + prev hash).
  State in `~/lane_agent/state.json` (atomic replace). Exits cleanly at `--max`; Ctrl-C safe.
  Console reads only — never STOR/DELE/MKD, never :9021/:9090.
- `ps4ctl correlate --tid <TID> [--observation FILE|-] [--since <UTC>] [--ladder FILE] [--klog FILE] [--anchor FILE]`
- `ps4ctl lane-status` — last 10 decisions, readable.

## CLOSED verdict taxonomy (priority order) — shipped classifier, do not drift
1. `NOT_INSTALLED` — tid absent from installed tile list (`/user/app` listing at observation time).
2. `IMAGE_REJECTED` — bounded klog evidence attributable to the tid shows the loader sequence
   `EXEC …eboot.bin → copyin=… → 0xa0020105 PRX_INVALID_IMAGE`. Fires even when NO new bundle
   appears under `/data/sce_coredumps/` (silent load failure). Build-side corroboration:
   SELF segment-table tail `0x70` = module-info only (pre-decided, vault 2026-12-28-ps4-prx-invalid-image);
   `0x80` = SCE relocation payload (launch-validated).
3. `STALE_ARTIFACT` — a probe-output file is present but NOT credited: same content sha256 as the
   baseline sample and/or MDTM predates `--since` beyond the ±120 s tolerance. Next-step proposal is
   "confirm the launch actually happened" — never credit a leftover (a Probe8 `v8c_entry.txt` can
   never produce `FIRST_WRITE_OK` for a Probe9 cycle).
4. `STEP_FAIL@<step>` — write credited, ladder file parsed (`L01`/`L01B`/`MP1`/`MP2`/`L99` line
   tokens): first missing canonical token = failed step. Proposal always evidence-before-relaunch
   (crash-list/crash-pull + bounded klog decode) — owner COS.
5. `FIRST_WRITE_OK` — write credited (`new_file`/`content_changed`, new sha, MDTM inside the launch
   window) AND control lane shows `L01` / ladder lane shows `L99`.
6. `EXEC_OK_NO_WRITE` — permitted ONLY on a POSITIVE execution signal: attributable `EXEC <path>
   [user]` line with no trailing `0xa0020105`, and no credited write. Never inferred from absence.
7. `EXEC_UNCONFIRMED` — the explicitly uncertain class: klog evidence unavailable, stale, or not
   naming the tid. Proposal: operator launches once, COS captures `ps4ctl klog 60` in the window,
   re-run correlate.

## Write-credit rule (content identity, not path existence)
Each sample records name + size + MDTM + sha256 (≤256 KiB cap). Observations distinguish
`new_file`, `content_changed`, `mdtm_changed`, `file_gone`, `dir_new/gone`, `tile_new/gone`;
same name+size+MDTM+sha ⇒ NO observation (unchanged). A write is credited only on
`new_file`/`content_changed` with a new sha256 and MDTM ≥ `--since −120 s`.

## Clock calibration (do not re-derive)
Console FTP `MDTM` is UTC-based, no timezone shift, ≤~1 min drift — operator-calibrated
2026-12-28T21:15Z: `MDTM /data/MKWPROBE/probe_out.txt` returned **`213 20261227212041`**
(= 2026-12-27 21:20:41 UTC), matching the independently recorded Probe4-era landing time
(2026-12-27 21:20 UTC, sealed evidence); ATLAS wall clock at probe time `2026-12-28T21:15:35Z`.
Therefore `--since` is UTC and compares directly, with a documented ±120 s tolerance band
(`MDTM_TOL`). Classifier startup self-check: re-MDTM the anchor (default `probe_out.txt` →
expected `20261227212041`, stored in `~/lane_agent/clock_anchor.json`); if
|observed − expected| > 300 s ⇒ `clock_skew` field is emitted and any `STALE_ARTIFACT` /
`FIRST_WRITE_OK` / `STEP_FAIL@*` verdict is downgraded to `EXEC_UNCONFIRMED` with a re-verify
proposal instead of trusting the window.

## Proposals only (jurisdiction)
`correlate` emits proposals — a numbered next step + owner lane (COS / build-lane / operator-at-TV) —
never actions. Staging and launch remain operator-gated: no STOR/DELE in these verbs, no payload
launch, no :9021/:9090, no cron.

## Single-writer rule for `~/lane_agent/*.jsonl`
One writer per file. `watch` refuses to start if `~/lane_agent/watch.pid` names a live process;
observations/decisions/mc_pending are append-only, state.json is written via tmp+rename
(Ctrl-C never truncates). No other process may write these files.

## Anti-cron rule
The watcher is operator-started and bounded (`--once`, `--cycle N --max M`, hard cap 2000 samples).
Cron/polling must NEVER be used to detect operator launches — an in-tool watcher is allowed only
as a bounded, operator-started process.

## Mission Control handoff (documented surface, honest gap)
ATLAS Mission Control `:8090` (bind `100.65.51.5`): `GET /health` open, but the `_founder_gate`
middleware (`backend/api/main.py`) 401s every other GET and EVERY POST without a founder session;
there is no documented card/event ingest route, and the `atlas-mission-control` skill's bridge
(`hermes_bridge.py` → `atlas/state/ingestion_logs/`) is not installed on ATLAS. Per protocol the
agent does NOT invent endpoints: each card is appended to `~/lane_agent/mc_pending.jsonl` with the
live probe (`mc_probe: health 200, snapshot 401, card_channel founder-gated-401`) so a
founder-session or bridge install can drain it. Cards only — no new dashboard, no new service.

## Proven (2026-12-28, real data + synthetic suite, all asserts green)
- `watch --once` captured the 20:5x/21:2x live baseline (12 probe entries incl. content hashes,
  1 coredump bundle `NPXS20998_1798484824`, 39 tiles) — clock self-check delta 0 s.
- Synthetic: PRX-with-no-bundle → `IMAGE_REJECTED`; no-evidence → `EXEC_UNCONFIRMED`;
  clean EXEC → `EXEC_OK_NO_WRITE`; old-MDTM/identical-hash → `STALE_ARTIFACT`;
  new-sha-in-window control L01 → `FIRST_WRITE_OK`; ladder L01/L01B/MP1 no MP2 → `STEP_FAIL@MP2`;
  anchor mismatch (|delta| 85159 s) → `clock_skew` + downgrade to `EXEC_UNCONFIRMED`.
- Real: `correlate --tid MKWV00008` → `NOT_INSTALLED` with build join exact
  (pkg sha `f8cce818cde37bb5…`, gate PASS 85% from `pkgout-pg8/vet-MKWV00008-20261228.txt`,
  eboot debug-SELF tail `0x80`, sysites 0 sites, output `/data/MKWPROBE/v8c_entry.txt`).
