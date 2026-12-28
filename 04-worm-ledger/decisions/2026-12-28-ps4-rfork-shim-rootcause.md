---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-rfork-shim-rootcause.md
---

# PS4: ROOT CAUSE of the loader's own SIGSEGV at spawn — fleet-vendored `rfork_thread` shim plants the child trampoline at the wrong slot; `acmgr` pattern failure confirmed a red herring; runtime image base is 0x4000

Proven by disassembly of `/home/atlas/stage/elfldr-3138829-dbg.elf` (501,864 B, `4dd810f0ae934d015eed88fff3b72cafb0c10e3fff82e3ee3d8619d7194a210d`) and `/home/atlas/stage/elfldr-3138829.elf` (501,008 B, `11616a5550e90a633fbd8d5630a6b2c8b5a4e7fd8a2bc4d32108d02937e4efe9`) against the known-good `/home/atlas/stage/retr/console-working.elf` (437,744 B, `dcce7db3658d1591a38399b4ce9ba25281985db546f2c968148f80b6397dc281`). Supersedes the *cause hypothesis* in [[2026-12-28-ps4-dbgbuild-attribution]] (immutable; its evidence and fingerprint attribution stand). The page-flag root cause in [[2026-12-28-ps4-pageflag-rootcause]] is independent and untouched.

## Premise correction: runtime image base = 0x4000, not 0
In both crash captures `BrF` equals the `ret` of the C `__syscall()` wrapper at image offset `+0x1a3`: clean build `__syscall` = vaddr `0xb830–0xb9d3` → `ret` `0xb9d3` → **+0x4000 = `0xf9d3` = observed BrF**; dbg build `0xba70–0xbc13` → `ret` `0xbc13` → **+0x4000 = `0xfc13` = observed BrF**. Under base 0 those values land mid-instruction and no branch can exist there. Therefore fault vaddr = reported `rip` − 0x4000 (e.g. `0xfc02` → `0xbc02`, file offset `0x11c02`), and all earlier payload-side address arithmetic must be re-checked against this base.

## Mechanism (both crashes, one bug)
`main` (`source/ps4/bootstrap-elf.c:116`) → `elfldr_spawn` (`source/ps4/elfldr.c:827`, calls `rfork_thread` at `0x27f6`) → **vendored shim `rfork_thread` @0xaa00 from the fleet include `/home/atlas/elfldr2-build/inc/libc_overlay.c` (NOT upstream)** → `ps_syscall` @0xbc20 → `__syscall` @0xba70 → `syscall(251 /*rfork*/, flags, s, 0,0,0,0)`, where the shim sets `s = stack - 16` and writes `rfork_child_tramp` to `*s`.
Child resumes inside `__syscall` right after `syscall`:
```
bbfe: 0f 05        syscall        <- child resumes at bc00, rsp = s
bc00: setae %cl; mov %rax,%rdx; neg %rdx; test %cl,%cl; cmove %rdx,%rax
bc0f: add $0x58,%rsp
bc13: ret          <- BrF in BOTH captures: pops [s + 0x58] = [stack + 0x48]
```
The planted word at `s` is never read. Observed: popped word `0` → child jumps to 0 (`rip 0`, `BrT 0`); popped word `0xfc01` → executes one misaligned byte (`93` = `xchg %eax,%eax`) then at `0xfc02`: `c1 48 89 c2` = `addl $0xc2,0x89(%rax)` with `rax = 0` (fork return) → fault at VA `0x89`. `rfork_child_tramp` @0xaa90 (which would load `rfork_g_func`/`rfork_g_arg` and call `elfldr_rfork_entry` @0x31d0) is never reached — matching klog: no child-side markers ever printed. No payload/socksrv entry math is involved yet (`elfldr_load` runs after exec).

## acmgr scan = red herring (proven)
`lib-ptrace/source/ptrace.c`: `patch_ps4_ptrace_core()` treats a failed `patch_ps4_acmgr_debug_gate()` as fatal (`G2: acmgr FAILED` → −1) and `elfldr_spawn` would bail before `B10`. The capture shows no `G2/G3/G4 FAILED`: `A2/A3 match=0 errno=2` are only the before/after AOBs missing on 14.00, and the third (`legacy_pattern`) scan succeeded (`F1 match=ffffffff9e08f830`) → gate returned 0 → everything through `B9 pre-spawn err=0` passed. `elfldr_raise_privileges`/`pt_mprotect` run in the **parent after NOTE_EXEC** and were never reached. The stale 14.00 ACMGR AOB `554889e5e857c9060031c983f8010f94c189c85dc3` (kernel text `ffffffff9dcdc000`, size `0xcfe880`) is a real maintenance item, not this crash.

## Structural delta vs the working loader
`console-working.elf` has **no** in-image `rfork_thread`: `elfldr_spawn` (0x45a0) does `call *0x172a5(%rip)` → GOT/GLOB_DAT import resolved to Sony libkernel's real `rfork_thread`. Our 3138829-lineage builds are fully static and substitute the hand-rolled shim ("maps bootstrap raw without resolving libc imports"). So the regression is **our shim**, not upstream commit `3138829` and not FW 14.00.

## Fix under test (staged as `elfldr-fix3.elf`)
One-line plant-slot correction in `libc_overlay.c` (backup kept as `libc_overlay.c.orig-20261228`): write the trampoline to the slot the post-resume `ret` actually pops — `*(volatile unsigned long *)(s + 0x58) = rfork_child_tramp;` — with the syscall's `stack` argument left as `s`. Build gates required before staging: (a) this build's epilogue `add $0xNN,%rsp; ret` value must equal the plant offset; (b) the page-flag OR-merge must be compiled in. Also flagged, not yet fixed: `rfork_shim.c` (socksrv link) calls `syscall(261, ...)` — wrong number (251), same convention issue. Kernel-native alternative (UNVERIFIED on 14.00): `syscall(251, flags, stack, func, arg)` letting libkernel place the child at `func`.
