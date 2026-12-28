---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/lane-taxonomy-amendment-wrote-then-crashed.md
---

# Lane Taxonomy Amendment: WROTE_THEN_CRASHED (extends, does not edit, the sealed 2026-12-28-lane-cross-talk-agent.md taxonomy)

## Why this amendment exists (the mislabel, on the record)
At 22:26Z 2026-12-28 the operator installed and launched Probe8 (`MKWV00008`,
control, PKG sha `f8cce818…`, eboot sha `00ba8394…`) at the TV. The debug-SELF
FPKG app **executed on real hardware**: `/data/MKWPROBE/v8c_entry.txt`
(MDTM `20261228222628`, 143 B, sha256 `87e64105929aac3ab4a131e549333c0693a02d2806b00e2bf01fb7802cc85d25`)
carries the complete mode-7 report (L01 `open_fd=13 main_fn=0x400420`, L01B TLS
canary intact). A crash bundle `MKWV00008_1798496784` was created for our own
tid in the same sample. The lane classifier nevertheless returned
`STALE_ARTIFACT` — reason `no new_file/content_changed observation for this
file` — because newness at that time required a live `watch` diff event, and
the operator had launched **without a watch (the normal case)**. A real
hardware success was labelled debris. That was wrong, and per the WORM policy
the sealed seven-state record stays immutable; this entry amends it.

## Amended taxonomy (8 states, closed)
`NOT_INSTALLED | IMAGE_REJECTED | STALE_ARTIFACT | STEP_FAIL@<step> |
FIRST_WRITE_OK | EXEC_OK_NO_WRITE | EXEC_UNCONFIRMED | WROTE_THEN_CRASHED`

**WROTE_THEN_CRASHED** is the compound honest state: the output write is
credited inside the launch window **and** crash evidence for that same tid
exists (live `<TID>_<epoch>` bundle dir, a dir_new/new_file observation row
naming it, or crash lines — `# signal:`, `notifyAppCrash`, `kick coredump` —
in an attributed klog capture). When both hold, a clean write verdict
(FIRST_WRITE_OK / STEP_FAIL) must never be reported; the proposal is always
*decode the bundle before relaunch* (owner COS, evidence-before-relaunch).

## Corrected newness rule
`new_file` / `content_changed` MAY be derived from the **recorded baseline
sample alone** when no watch was running: file ABSENT from a usable pre-launch
baseline (baseline ts older than the file MDTM by more than the MDTM
tolerance) ⇒ `new_file`; PRESENT with a different hash ⇒ `content_changed` —
combined with `mdtm_within_window` and a non-degenerate content hash. The
absence of a live `watch` event NEVER downgrades a genuinely new artifact.
`STALE_ARTIFACT` is reserved for the true stale cases only: hash identical to
the recorded baseline, or MDTM outside the launch window.

## Grounding (all console evidence, read-only)
- Fatal block: archived klog `20261228-222608.log` (harvester): SIGSYS (12),
  pid 126 (= report pid), rip `0x8000028bc` = libkernel.sprx+0x28b0 stub
  (`mov rax,1; mov r10,rcx; syscall`) — FreeBSD-compat `exit` NR 1 denied by
  the FPKG-app seccomp policy AFTER the full report was written. Death point
  is bounded by the report: mode 7 prints L01+L01B and nothing further;
  143 B is the exact complete length.
- Post-mortem + sandbox reproduction + v4 teardown fix:
  `atlas:~/console_evidence/MKWV00008_1798496784_klog/FINDINGS.md`.
- Re-verified live: `ps4ctl correlate --tid MKWV00008 --since
  2026-12-28T22:20:00Z` now prints `WROTE_THEN_CRASHED` with credit reason
  `new_file(baseline-diff)`; fixture suite (incl. new caseG/caseH)
  `SUITE-FAIL=0`; `contract-check` `CONTRACT-OK` exit 0.
- Code/contract/canon in lockstep: `~/ps4_forensics.py` classifier,
  `~/lane_agent/CONTRACT.md` §3, `ps4-goldhen-ops` skill
  `references/lane-cross-talk.md`.

## Status
Supersedes nothing; extends the seven-state sealed record
`04-worm-ledger/decisions/2026-12-28-lane-cross-talk-agent.md` with state 8
and the corrected newness rule. The old record and its evidence remain valid
exactly as written.
