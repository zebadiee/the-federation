---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
---
# 2026-12-28 — Operator consent: console crash-evidence forensics tooling (read path) + tool contract

## 1. Operator authorization (standing, for diagnosis only)
The operator explicitly authorized COS (chief-of-staff sessions) to **read console crash
evidence directly from PS4-182 (192.168.1.177, FW 14.00, GoldHEN 2.4b19.x) without
per-instance permission**, covering exactly these read surfaces:
- GoldHEN FTP `:2121` read ops (LIST/RETR/SIZE/MDTM) — no STOR/DELE/RNTO under this consent;
- pulling crash bundles from `/user/data/sce_coredumps/<TITLE_ID>_<epoch>/`
  (`.sorbisdmp`, `.orbisdmpmanifest`, `orbiscore-*.orbisstate`, `report.log`);
- capturing the GoldHEN klog stream on **TCP `:3232`** (single-client server: one retry with
  short backoff, hard deadline, never a dangling connection);
- listing installed titles under `/user/app/` with sizes;
- reading app/pkg files over FTP for fingerprinting (e.g. `/data/pkg/`, `/user/app/<TID>/app.pkg`).

Purpose is **diagnosis only**. This consent exists because this week repeated rounds of
"staged+launched, died with zero output (CE-34878-0)" burned operator TV cycles while the
crash evidence already sat unread on the console (`/data/sce_coredumps/`, `/data/sce_logs/`,
GoldHEN `# crash:` / `# signal:` klog blocks).

## 2. Standing limits that remain unchanged
- **No launching, no payload firing, no Tier-1 state changes** under this consent.
  Nothing in these verbs may contact `:9021` (elfldr) or `:9090` (PayLoader/BinLoader).
- **PKG VET GATE stays mandatory before any FTP STOR**: mechanical vet (see §4) must print
  **PASS with confidence ≥ 80%** before staging; staging itself additionally requires the
  explicit `--write` + `--i-vetted` flags on `staged`, single-writer discipline, and
  pull-back sha256 verification.
- Firmware never changes without explicit Tier-1 approval; `trust_guard.sh` untouched;
  existing WORM files untouched (this doc is an addition, per WORM append-only rules).

## 3. Evidence-before-relaunch rule
**Crash evidence must be pulled/read BEFORE any relaunch is requested.** A relaunch (or even
Crash Reporter CleanUpCore, which DELETEs each coredump bundle ~1 min after the fault) can
overwrite or sweep the evidence. Sequence per crash: `crash-list` → `crash-pull <id>` (+
`klog` capture while live) → decode → report → only then propose a relaunch to the operator.

## 4. Tool contract
Lives on ATLAS: **`~/bin/ps4ctl`** (single control surface, extended 2026-12-28) delegating
forensics verbs to **`~/ps4_forensics.py`** (stdlib-only Python 3; evidence root
`~/console_evidence/`). Read-only by default; mutating verbs print a one-line dry-run first
and refuse without `--write`.

| verb | behavior |
|---|---|
| `crash-list` | enumerate `/user/data/sce_coredumps/*/` — title id, epoch→UTC, per-file sizes |
| `crash-pull <id>` | RETR whole bundle → `~/console_evidence/<id>/`, sha256 every file, write `MANIFEST.sha256` |
| `crash-dump <id>` | decode FACECS header (magic, region table; body is sealed-key encrypted — marked TODO with exact offsets), print manifest/report.log, then x-ref archived klog segments (`/mnt/atlas_arch/ps4-crashlog/klog/`) for the fatal block: signal/reason/fault/rip + `# dynamic libraries:` module map with `rip − base` per candidate (first BrT/BrF pair only) |
| `klog [secs]` | capture `:3232` stream (default 30 s, cap 300) → `~/console_evidence/klog_<utc>.log`; prints `# crash:` / `# signal:` / `# rip:` / elfldr / app lines; one retry w/ backoff on the single-client server, hard deadline, socket always closed |
| `installed` | `/user/app/` title table with app.pkg + dir sizes (verified 64-bit SIZE, no wrap) |
| `pkg-info <file-or-console-path>` | sha256 + fingerprint via `~/pkginfo.py` + `param.sfo` parse (PSF0 **and** `\x00PSF1` in-pkg layout) + embedded `eboot.bin` extraction (PkgTool.Core `pkg_extract`, `DOTNET_ROLL_FORWARD=LatestMajor`) with SELF-magic identity + sha256 |
| `vet <pkg…>` | PKG VET GATE mechanically, numbered report → `CONFIDENCE: NN%` → `VERDICT: PASS/FAIL` (PASS requires ≥80 and no hard FAIL; MANUAL items cap confidence at 85). Checks: PKG magic/size/content-id; param.sfo keys; TITLE_ID `^[A-Z]{4}[0-9]{5}$`; CONTENT_ID embeds TITLE_ID; eboot debug-SELF magic `4f15 3d1d` (raw ELF ⇒ CE-30008-1 class FAIL); embedded ELF `e_type` `0xFE10`/2 pass, `ET_DYN/PIE` ⇒ CE-34878-0 class FAIL; DT_NEEDED vs SDK stubs; UND count; SFO frozen-shape note. Never-automatable checks print `MANUAL:` (per-symbol import resolution, sandbox pre-run of signed bytes, output-path writability, control title) instead of silently passing |
| `staged <pkg…>` / `dele <path>` | mutating, **off by default**: dry-run line first; requires `--write` (and `--i-vetted` for staged ⇒ VET GATE must have passed) |

Measured on the live console 2026-12-28: bundle `NPXS20998_1798484824` (crash 19:07:04 UTC)
listed, pulled (5 files, sha256-manifested) and decoded; FACECS region layout re-confirmed
(plaintext header 0x000–0x12F, region table, body sealed-encrypted, sealed nonces @0x58/0x98);
klog x-ref decoded a real fatal block (SIGSYS/12 on `GoldHENLoader`, rip 0xfc00, 18-module map);
klog `:3232` capture produced a live segment file; `vet` PASSed `MKWVKPROBE5-pg.pkg` at 85%
(debug SELF + `ET_SCE_EXEC` 0xFE10 + 0-UND static lane) and correctly FAILed a first-pass
gate-misexpectation, proving the gate bites.
