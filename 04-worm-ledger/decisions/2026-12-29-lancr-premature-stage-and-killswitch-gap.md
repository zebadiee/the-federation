---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/lancr-premature-stage-and-killswitch-gap.md
---

# MKW LANCR premature STOR + kill-switch coverage gap (PS4-177, 2026-12-29)

Governance incident found by inspection on 2026-12-29 and remediated the same session.
Console PS4-177 (192.168.1.177, GoldHEN FW14.00), lane controller ATLAS. All facts below
were re-verified by live reads (MLSD/RETR) or file reads; console access for remediation
was READ-ONLY — nothing was removed or restaged on the console.

## 1. Timeline (UTC, from file mtimes and console MLSD modify times)

- **00:24** — operator armed the kill switch: `~/lane_agent/autonomy.off` created (mtime
  confirmed; flag left in place, operator-owned, never deleted by remediation).
- **00:45** — vet report `~/mkw-ps4/pkgout-v20/vet-MKWV00020-20261229.txt` written for pkg
  `1d80c90820eb9f0ccd1fa178376bc15424b8c4f16e9637da8e1639b26a5c6ccd` (6,619,136 B). It
  contains **two FAIL lines and NO `VERDICT:`/`CONFIDENCE:` line at all**:
  Q4 import NID `Cg4srZ6TKbU` (libkernel `sceKernelRead` stub) not in the FPKG/v11
  import-lib union; Q6 "PKG header size field not matched (file=6619136)".
- **01:09:02** — FTP `MKD` created `/data/MKWPROBE/queue/` and `/data/MKWPROBE/results/`.
- **01:09:16** — STOR of `/user/data/pkg/[MKWV00020] MKW LANCR.pkg` (6,619,136 B,
  MLSD modify=20261229010916) — **45 min after the kill switch was armed**.
- **01:11:31** — `/data/MKWPROBE/queue/ACTIVE.json` (51 B) written, exact bytes
  `{"action":"launch","title_id":"MKWV00011","pkg":""}` — written by the queue-push path,
  which at that time was **not** covered by `_autonomy_gate()`.

## 2. Exact hashes and the staged-bytes wrinkle

- ATLAS gated-record candidate: `~/mkw-ps4/pkgout-v20/…MKWV00020….pkg` = `1d80c908…`
  (the bytes the 00:45 vet report actually vetted).
- **Console copy (RETR): `9d8bb75cfce06e9c8369999f2f109525d2ea98772beefc124658d9697688bd19`**
  — identical size, but it matches `~/mkw-ps4/v20/pkgout/IV0000-MKWV00020_00-MKWVKPROBE000020.pkg`,
  a *different* v20 build in a directory invisible to `ps4ctl lineage`'s `pkgout-*` glob.
  Therefore **the staged bytes had no gate report of any kind** — not even a failing one.
- `ps4ctl lineage MKWV00020` → `NOT_INSTALLED` (`/user/app/MKWV00020` 550): nothing on the
  console consumes `/data/MKWPROBE/queue/`, so the queued `MKWV00011` job is **inert** and
  stays inert unless the operator installs the gate-failed `MKW LANCR` tile.

## 3. Standing rules violated (three)

1. **Gate PASS-before-STOR** (`references/fpkg-install-gate.md`, sealed start-point WORM
   `52fb097`): staging requires `VERDICT: PASS` ≥80% on the exact bytes. The STOR happened
   with a failing report for one build and no report for the staged bytes.
2. **Proposals-only while `autonomy.off` exists** (sealed consent
   `2026-12-28-console-conduit-garlic-wrapper-start-point`): MKD, STOR and queue-push all
   executed console writes while the operator veto flag was armed; the queue writer bypassed
   the gate entirely.
3. **Hash-pinned authorization, no retail prefix admission**: the v20 launcher's in-app
   allowlist was a prefix list `{MKWV, FPKP, PCJS, CUSA45056}` — a retail CUSA prefix, and
   no pinning by `contentID`+pkg/eboot hash as the sealed consent requires.

## 4. Remediation shipped (2026-12-29, verified)

- **Single mutation choke-point**: `ps4_forensics._mutation_gate()` is now called at the top
  of every console-mutating verb (`push`/`staged`, `dele`, `mkd`, `queue-push`,
  `payloader-post`), BEFORE any FTP session opens; `Console(allow_write=True)` re-checks the
  flag at session time as a second layer and refuses raw writes on read-only sessions.
  Proved with the flag armed: all five verbs exit **2** with `MUTATION-REFUSED`, each audited
  to `~/lane_agent/allowlist_checks.jsonl` (`verb=push/dele/mkd/queue-push/payloader-post …
  BLOCKED_BY_KILL_SWITCH`), and post-test MLSD showed **zero bytes changed** on the console
  (queue/ still only `ACTIVE.json` 51 B modify=20261229011131; results/ empty; /data/pkg
  unchanged).
- **App-side pinned allowlist**: MKWV00021 `MKW LANCR21` (fresh tid/cid
  `IV0000-MKWV00021_00-MKWVKPROBE000021`) replaces prefix auth with a compiled-in pin table
  (exact TITLE_ID + embedded CONTENT_ID scan + whole-file SHA-256 via in-app SHA-256; pins
  = MKWV00011 `c221e603…`, MKWV00013 `d8f70624…`, XEMU00001 `e10f4894…`, all verified against
  real records). Build script SRC-GUARD fails on any CUSA string literal, any `pfx()`-auth
  site, or non-IV0000 pin. Gate: `ps4ctl vet` → **VERDICT: PASS 85%**, first pass
  (`pkgout-v21/vet-MKWV00021-20261229.txt`); sandbox pre-run of the signed bytes reaches the
  queue-open and fail-safes to park. Q4 fixed by dropping the unproven `Cg4srZ6TKbU`
  (`sceKernelRead`) dependency in favour of the console-proven `read` import; Q6 was a
  **checker artifact** (v20 build header byte-identical to the gated v11 header up to the
  content-id; the 00:45 checker variant parsed a size field that the 0x7fCNT debug container
  does not carry) — the canonical `ps4ctl vet` is the sealed gate; nothing was shipped around.
- **Not staged**: no STOR performed. Hashes recorded in `ATLAS:~/mkw-ps4/SHAS-v21-staged-ready.txt`
  (pkg `95298fde5831820806984e03ccb6714634897cb7ee7675d72c93d233c4c9e5be`, 6,619,136 B;
  eboot `57dfaf73a9f85d147aa1629eafd2cf24af9c0e67e8be930b5ae867f18536f665`).
  `~/mkw-ps4/v20/QUEUE-PROTOCOL.md` marked SUPERSEDED; queue verbs documented as
  autonomy-gated in skills (`ps4-app-launcher-lane`, `ps4-goldhen-ops` install-gate ref,
  `ps4-lane-conduit-ops`); the prefix-allowlist pattern is recorded as PROHIBITED.
- **Legitimate queue clearance, going forward**: either the operator deletes the job by hand
  on the console (their hand, their audit trail), or the operator lifts `autonomy.off`
  (their decision) and the gated `dele`/queue verbs run with audit. Both paths are
  operator-owned; the agent cannot clear a queue while the switch is armed.

## 5. Operator decision list (nothing below is agent-executable)

1. **Delete from console?** `/user/data/pkg/[MKWV00020] MKW LANCR.pkg` (`9d8bb75c…`) and
   `/data/MKWPROBE/queue/ACTIVE.json` (51 B, names `MKWV00011`): recommend delete. DELE is
   operator-owned; needs explicit go-ahead. The `queue/`+`results/` dirs may stay (harmless
   while no consumer app is installed).
2. **Do NOT install `MKW LANCR` (MKWV00020)** while its lineage is `NOT_INSTALLED`/gate-
   failed and its auth model is prefix-based. Installing it is the only way the queued
   `MKWV00011` launch job could ever run.
3. **Title-ID collision to resolve before staging**: ATLAS also holds
   `~/mkw-ps4/console-stage/IV0000-MKWV00021_00-MKWVBOOT10000021.pkg` (46,858,240 B,
   `eb676a56e1de2e687f3294e127d33d5c741b00c443e5f6e55cf87d047b52bbca`, mtime 01:30) — a
   second, unrelated artifact claiming title `MKWV00021`. One content ID = one lineage (WORM
   2026-12-29 §2); one of these two must be re-identified before either is staged. Neither is
   installed on the console.
4. **Lineage blind spot fix**: `~/mkw-ps4/v20/pkgout/` and `console-stage/` sit outside the
   `pkgout-*` glob that `lineage`/`vet` scan; recommend moving build outputs into the
   canonical naming so no ungated bytes can again pass as records.

## 6. To clear the queue legitimately (reference)

With `autonomy.off` armed the ONLY sanctioned paths are operator-hand console deletion or
operator-lift of the flag followed by the audited gated verb. There is no agent-side bypass;
any env override (`PS4_LANE_AUTONOMY_FLAG`) is itself audited and belongs to the operator.
