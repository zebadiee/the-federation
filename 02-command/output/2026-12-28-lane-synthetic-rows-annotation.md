---
branch: 02-command
role: annotation
worm: false
status: draft
date: '2026-12-28'
system: fed-0.1.0
---

# Lane ledger synthetic-row annotation (out-of-band; sealed rows unchanged)

Append-only contract means these `decisions.jsonl` rows stand unedited; this note is
the authoritative out-of-band annotation.

## Sealed synthetic (drill-fixture) rows — NOT console evidence
MKWV00009 `STEP_FAIL@MP2` at 21:23:24Z, 21:47:39Z, 21:52:22Z, plus two later
re-drill replays at 22:08:08Z and 22:14:00Z (MKWV00008 fixtures in the
22:13:55–22:14:02 sweep). All sourced `installed_source=observation-context`,
`output_file.sha256='cccc'x64`, synthetic pid/AUXV. Root-cause audit
(sa-0-73054901, conf 92): MKWV00008/9 were never installed on the console;
sole live verdict for the tid is `NOT_INSTALLED` (21:29:14Z). Zero console
fault. Do not re-litigate MP2 as a real halt.

## Guard deployed same day
`ATLAS:~/ps4_forensics.py` synthetic-evidence guard (backup
`ps4_forensics.py.bak-pre-synth-guard-20261228T221530Z`): `STEP_FAIL@*` and
`FIRST_WRITE_OK` now require live-sample source + credible 64-hex non-degenerate
sha + live `v3b_probe.c` ladder markers; violations downgrade to
`NOT_INSTALLED`/`EXEC_UNCONFIRMED` with reason in `synth_guard`. Replay of the
three drill rows: all downgraded. Positive control: live-shaped evidence still
yields `FIRST_WRITE_OK`. `contract-check` exit 0; sealed-history md5s unchanged.
Known limits: strict ladder parse is v3b-format-pinned; offline
`--observation` replays can never yield write verdicts (by design).

## Sweep-source status
No resident lane/synth/correlate process on ATLAS post-22:15Z (pgrep clean).
Extra replays were one-shot drill invocations during the guard task itself.

## next_exact_step
Operator TV cycle: install+launch `[MKWV00009] MKW VK Probe9.pkg`
(sha `59da6f2b6aa5adb2…`, vet PASS conf85, staged `~/mkw-ps4/console-stage/`).
COS then klog-60 in launch window + FTP-GET `/data/MKWPROBE/v8l_entry.txt` +
credit vs real sha256 — the Stage B (garlic-wrapper) drafting gate.
