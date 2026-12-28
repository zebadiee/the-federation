---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-pageflag-rootcause.md
---

# PS4: ROOT CAUSE — pre-fix `elfldr` mprotect loop strips X from pages shared by code and data; the console is running a pre-fix loader

Refines [[2026-12-28-ps4-entry-math-exonerated]]. No earlier entry altered.

## Root cause (settled)
The deployed loader is the **pre-fix** image of upstream `3138829` "Fix PS4 payloads crashing when code and data share a page". Its protection pass applies flags **per PT_LOAD segment in program-header order** over page-rounded ranges, with **no per-page OR-merge of overlapping segments**. Every ladder payload has a read-only `PT_LOAD` at `p_vaddr = 0x470` (`.dynsym`/`.rodata`); `TRUNC_PG(0x470) = 0x0`, so that segment's `pt_mprotect(R, page 0 …)` re-protects the **same page** that the R-X text segment just made executable, leaving the entry page `R--`. The kernel obeys: all `pt_mprotect` (`SYS_mprotect` via `source/ptrace.c:1408`) returned 0 and no `LOG_PT_PERROR` appears in any of the 9 klogs, so candidates "sandbox drops PROT_EXEC" and "missing caps" are **refuted** — the loader removed X itself.

Offline replay of the pre-fix loop over the real ladder ELFs reproduces every observed fault address (entry page ends `R--`, `user read instruction, protection violation` at rip = base+entry: `0x2000043f0`, `…4440`, `…4490`, `…4310`, `…43e0`, `…5258`, ET_EXEC `0x4003f0`). Canary-shaped payloads (no mid-page non-X `PT_LOAD` overlapping text) spawn — exactly the observed asymmetry. `l4b`'s `read data @0x1 / page not present` is a separate downstream null-deref, not this bug.

## COS independent verification
- `readelf` of `l0.bin`: `LOAD p_offset 0x4000 vaddr 0x0 R E` then `LOAD 0x4470 vaddr 0x470 R` → overlapping page 0, matches the mechanism.
- `git merge-base --is-ancestor 3138829 HEAD` → **YES**; `~/elfldr-nxg` HEAD **==** `3138829` on `main`, and the working tree `source/ps4/elfldr.c:147-161` `elfldr_page_prot()` contains the OR-merge `prot = (prot == -1 ? 0 : prot) | PFLAGS(phdr[i].p_flags)` across every covering `PT_LOAD`.
- Timeline: running loader `/tmp/elfldr.elf` (`dcce7db3…`, 437,744 B) was built **2026-12-27T01:00Z** from `nxg-master@790b232`; `3138829` is dated **2026-12-27 02:17:49 -0500 = 07:17Z**. The console's loader predates the fix by ~6 h — hence "loader swap does not help" in [[2026-12-28-ps4-loader-restore-outcome]] was an artifact of swapping to another pre-fix build.

## Fix / next action (Tier-1, not yet executed)
Rebuild `elfldr` on ATLAS from `~/elfldr-nxg` @ `3138829` (fix present in tree), hash the new `elfldr.elf`, stage to `/data/payloads/`, launch via the TV PayLoader LaunchPad (**never** POST to `:9090`), then regression = re-push `l0.bin` (`e54dc16d…`) → expect fresh `l0.txt`, then `l4b.bin` (`7c9bd6cf…`) → expect `PROBE-V2: enter`. Operator instruction was explicit: **stop at root cause; no rebuild or push without sign-off.**

## Method note (retained)
`.sorbisdmp` bodies are encrypted with per-console sealed keys (entropy ≈7.999) — no offline VA-level map extraction; the crash's own klog record (`kick coredump` line maps pid → dump dir) is the fault-time protection source of truth. Artifacts on ATLAS `/home/atlas/mkw-ps4/dump_forensics/` (`REPORT.md`); skill `ps4-sorbisdmp-forensics`.
