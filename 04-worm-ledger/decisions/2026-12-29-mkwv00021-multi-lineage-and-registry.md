---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/mkwv00021-multi-lineage-and-registry.md
---

# MKWV00021 multi-lineage: foreign artifact identified, build registry, launcher moved to MKWV00022

Follow-on to WORM `2026-12-29-lancr-premature-stage-and-killswitch-gap` (§5.3/§5.4).
Console PS4-177 stayed READ-ONLY throughout (MLSD/MDTM/RETR only; no STOR/DELE/MKD).
`~/lane_agent/autonomy.off` untouched. Nothing deleted on ATLAS or the console.

## 1. The MKWV00021 collision is real and now fully identified

`~/mkw-ps4/console-stage/` holds **two byte-lines claiming title id MKWV00021**:

- `IV0000-MKWV00021_00-MKWVBOOT10000021.pkg` — 46,858,240 B, sha256
  `eb676a56e1de2e687f3294e127d33d5c741b00c443e5f6e55cf87d047b52bbca`, mtime 01:30Z.
  Produced by the **`~/sandbox-0106` "MKW BOOT1" experiment lane** (runtime-MKW boot
  ELF `mkw_boot1.elf` 48.9 MB → create-fself eboot `cc771510…` 45,034,640 B →
  `mk_stage_boot1.py` + `mk_pkg_boot1.sh` PkgTool.Core pkg_build; pubtool-era
  container shape: playgo chunks, GD_AC flags, encrypted PFS — unlike the lane's
  0x7fCNT debug containers). The console-stage copy is byte-identical to
  `~/sandbox-0106/stage-boot1/…`. **No vet report of any kind exists for it.**
  SFO: TITLE "MKW BOOT1", APP_VER 01.40.
- `IV0000-MKWV00021_00-MKWVKPROBE000021.pkg` (pkgout-v21) — the pinned-allowlist
  launcher, 6,619,136 B, sha `95298fde…`, eboot `57dfaf73…`.

`vet-MKWV00021-20261229.txt` lives in **pkgout-v21** (there is NO vet file in
console-stage) and covers ONLY the KPROBE launcher: its line 1 names
content_id `…MKWVKPROBE000021`, sha `95298fde…`, size 6,619,136. It covers
neither console-stage artifact's bytes.

## 2. Decision: lineage discovery is registry-first, glob is belt-and-braces

New build registry `ATLAS:~/lane_agent/build_index.jsonl`, appended at
build/package time via new verb `ps4ctl build-register --lane L [--vet-report R] PKG`
(idempotent per path+sha; tid/cid/shas read from the PKG itself; verdict is
parsed from an adjacent/--vet-report gate report, `none` when no VERDICT line —
never invented). Record schema:
`{ts, tid, content_id, path, pkg_sha256, eboot_sha256, vet_report, verdict, confidence, lane, size_bytes}`.
`ps4ctl lineage <TID>` now (a) reads the registry, (b) globs widened roots
(`~/mkw-ps4/pkgout*`, `~/mkw-ps4/**/pkgout*` incl. `v20/pkgout`, `console-stage`),
(c) prints EVERY candidate with lane + gate and flags
**MULTI-LINEAGE** whenever >1 distinct pkg sha256 claims one TID. sha256 is always
recomputed from live bytes; registry rows are discovery/annotation only
(REGISTRY-DRIFT flagged on mismatch). Backfilled from all existing pkg
records + the sandbox-0106 original; no fabricated verdicts.

Live proof (same session): `lineage MKWV00021` prints both artifacts +
MULTI-LINEAGE; `lineage MKWV00020` now surfaces the console-matching
`v20/pkgout` build `9d8bb75c…` labeled NO-GATE-REPORT (old glob missed it);
`lineage MKWV00013` shows `d8f70624… PASS 85%` + NOT_INSTALLED.
`contract-check` exit 0; `run_cases.sh` SUITE-FAIL=0 with new caseI asserting
MULTI-LINEAGE + blind-spot recovery.

## 3. Decision: launcher moves to clean title id MKWV00022 (no staging performed)

MKWV00021 stays double-claimed on record (neither artifact deleted; the boot1
line belongs to sandbox-0106 and stays un-staged until its owner re-identifies
or retires it). The launcher was rebuilt as
**`IV0000-MKWV00022_00-MKWVKPROBE000022`** (TITLE "MKW LANCR22", same pinned-table
design; SRC-GUARD unchanged: no CUSA literals, no prefix auth, exactly 3 IV0000
pins). Pins re-derived LIVE: MKWV00011 `c221e603…` (pkgout-v11 on-disk re-sha),
MKWV00013 `d8f70624…` (pkgout-v13 on-disk re-sha), XEMU00001 `e10f4894…`
(fresh console RETR of /user/app/XEMU00001/app.pkg 48,824,320 B + sha256).
Gate: `ps4ctl vet` → **VERDICT: PASS 85%**, first pass
(`pkgout-v22/vet-MKWV00022-20261229.txt`); pkg `0b2347d1…` 6,619,136 B;
eboot `b10ad352…` (pre-sign ELF byte-identical to v21 `4a2f677d…` — create-fself
nonce only). Hashes in `ATLAS:~/mkw-ps4/SHAS-v22-staged-ready.txt`; build
registered in build_index.jsonl. **No STOR.**

## 4. Pre-staging requirements for MKWV00022 (operator-owned, none met yet)

1. Operator decision on the console residue: `[MKWV00020] MKW LANCR.pkg`
   (`9d8bb75c…`) + queued `ACTIVE.json` (`launch MKWV00011`) deletion per prior
   record §5.1 — the queue is inert only while no consumer tile is installed.
2. Operator lifts `autonomy.off` (their decision) or performs console writes by
   hand; gated verbs then run with audit.
3. **MKWV00011 pin must NOT be silently dropped.** The installed MKWV00011 tile
   is the lineage-split `99c03f9f…` build (pkgout-pg11 lineage, no gate report);
   the compiled-in pin demands the gated `c221e603…` bytes, so **the v22 launcher
   will refuse its own queued MKWV00011 launch by design (fail-closed
   HASH_MISMATCH)** — this is correct behavior, not a bug. Before relying on a
   MKWV00011 launch: either stage+install the gated c221e603 build, or gate the
   installed 99c03f9f lineage and re-pin deliberately.
4. Staging itself requires vet PASS on the exact bytes to be STOR'd — already
   satisfied for pkg `0b2347d1…`; re-vet if any byte changes.
