---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-probe-death-stage-correction.md
---

# PS4 probe death stage — correction of the "early-stage" reading (addendum)

Addendum to [[2026-12-28-ps4-loader-restore-outcome]] §3. The sentence "headers then immediate socket close with 0 child bytes = early-stage death (elfldr stage-ladder signature), not a late crash" is **WRONG** and is withdrawn.

Decisive evidence, captured 11:16Z from klog `:3232` during the sealed `vk_icd_probe_v3.bin` push (20,728,576 B, `94b7aad9…`), pid 75 — the loader's own stage ladder ran to completion:

```
<118>[elfldr bootstrap] elfldr_spawn: pid 75: forked, waiting for exec
<118>[elfldr bootstrap] elfldr_spawn: pid 75: stopped inside exec
<118>[elfldr bootstrap] elfldr_spawn: pid 75: attached, relocating
<118>[elfldr bootstrap] elfldr_spawn: pid 75: running to its entry
<118>[elfldr bootstrap] elfldr_spawn: pid 75: at its entry, loading the ELF
<118>[elfldr bootstrap] elfldr_spawn: pid 75: ELF loaded and running
```

So under the restored loader (`dcce7db3…`) the 20 MB ET_DYN payload IS forked, exec-replaced, relocated, loaded and **run** — the spawn machinery is fully healthy. The payload simply never writes `/data/MKWPROBE/probe_out.txt`. Reinterpretation: zero stdio bytes on a `pipe=1` push means only that the probe writes nothing to stdout (it writes to a file); it is NOT evidence of early death. The failure is payload-side, after ELF load and before the report write.

Method note (why this was missed): klog `:3232` is bursty/buffered — a bare `timeout 8 nc :3232` can return zero lines even while healthy. klog must be captured CONCURRENTLY with each push (`timeout 25 nc :3232 > file &` before the POST). Absence of klog output is not evidence of absence of events.

Root cause is NOT established. Forensics lane (minimal ET_DYN rung ladder over the live `:9021`, ctor/libc/large-BSS discriminators) is running as delegation `deleg_b06bb25b`; its result will land in a separate record. No FPKG work started. Console untouched apart from payload pushes; loader and `:9090` untouched.
