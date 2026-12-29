---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/ps4-title-id-collision-and-evidence-lineage.md
---

# PS4 title-ID collision and evidence lineage (PS4-177, 2026-12-29)

Sealed correction to tonight's evidence hygiene, established by live reads on PS4-177
(192.168.1.177, GoldHEN FW14.00) on 2026-12-29 ~00:00–01:15 UTC, and made impossible to
repeat in tooling (`ps4ctl lineage` + CONTRACT §2 lineage field).

## 1. The collision: one content ID, two lineages

- The installed `/user/app/MKWV00011/app.pkg` tile hashes to
  **`99c03f9f2812e1538acf1dbda0e284427e2778acf50198ca4ae8ebc9448e4475`**.
- Tonight's gated build under the SAME content ID
  `IV0000-MKWV00011_00-MKWVKPROBE000011` is pkg **`c221e60338662048567513ca29e24a73b83ac723ba7ed9bd1017c7a079007a5c`**
  (embedded eboot **`521cf326376559bcf3d62b994a2d693f72e65d9a905c174456da540e3006f01b`**),
  which passed the mechanical PKG VET GATE at **PASS 85%**.
- The running tile's bytes correspond to an older, ungated ATLAS copy
  (`~/mkw-ps4/pkgout-pg11/`, no gate report), NOT the gated `pkgout-v11` bytes.
- Therefore: **the `PASS 85%` gate verdict applies ONLY to the `c221e603…` bytes.** Any
  claim about the running tile — crashes, behavior, fixes proven — must cite
  **`99c03f9f…`**, never the gate.

## 2. Standing rule: one content ID = one lineage

Every new build takes a **fresh TITLE_ID + CONTENT_ID**; no iteration ever reuses a
content ID. The lane ledger records the tuple **(tid, pkg_sha256, eboot_sha256,
gate_verdict)** per build, and every Mission Control verdict card carries the
`lineage` field (`LINEAGE-MATCH` / `LINEAGE-SPLIT` with both hashes / `NOT_INSTALLED`)
comparing the installed console `app.pkg` against the gated build record. A gate result
can never be silently attributed to bytes that are not installed. This rule is enforced
mechanically by `ps4ctl lineage`, `correlate`, and `contract-check` (drift without the
field for decisions from 2026-12-29T01:30:00Z).

## 3. What the running (`99c03f9f…`) build DOES prove

The park-instead-of-exit fix is proven **on hardware** by the `99c03f9f…` lineage, not
by the gate: `/data/MKWPROBE/fpkg11_out.txt` =
`FPKG-MINIMAL v3 / title=MKWV00011 / pid=145 / exit_path=park / END` — the app parked
instead of calling exit (NR1 SIGSYS-denied class) and produced no crash dialog. Hardware
proof and gate proof attach to different byte lineages and must be cited separately.

## 4. Coredump auto-sweep: harvest immediately, never infer after

`/data/sce_coredumps/` on this console is **auto-swept** — Crash Reporter CleanUpCore
deletes `<TID>_<epoch>` bundles ~1 minute after the fault (confirmed: the
`MKWV00008_1798496784` bundle is gone; the directory is now empty). Surviving evidence is
the archived klog segment (`/mnt/atlas_arch/ps4-crashlog/klog/20261228-222608.log`) and
the capture under ATLAS `~/console_evidence/MKWV00008_1798496784_klog/`. Therefore crash
evidence must be harvested to the klog archive **immediately** (watcher armed before the
launch attempt, per the evidence-before-relaunch rule) and must **never** be inferred
after the sweep — absence of a coredump post-sweep is not absence of a crash.

## 5. Forward build identity

The next launch-probe is staged as fresh identity **MKWV00013** (pkg
`d8f70624cb7f4fb8b171aac03eb78336ab01677503f55fc66e129e3c3a8e4905`, eboot
`fbe1b920eb5a1af62386a2c0493036bcc9ccf9ba489d6ea322eb193343ea9e20`, gate PASS 85%),
launch target **XEMU00001** (installed + allowlist-pinned pkg `e10f4894…`/eboot
`a183b382…`) — never MKWV00011's content ID.
