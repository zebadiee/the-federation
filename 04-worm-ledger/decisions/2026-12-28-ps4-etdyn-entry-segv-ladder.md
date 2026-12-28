---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-etdyn-entry-segv-ladder.md
---

# PS4: every ET_DYN payload SEGVs at the loader-set entry — Mesa/libc/init_array/BSS all exonerated

Corrects the attribution in [[2026-12-28-ps4-probe-death-stage-correction]] (which said payload-side after ELF load): the fault is at the entry address itself. Prior entries stay immutable.

## Ladder (8 pushes to :9021, one klog listener per push, console healthy throughout)
All rungs built on ATLAS `/home/atlas/mkw-ps4/ladder/`, pushed via `POST /status?pipe=1`, verified by report-file MDTM (all ABSENT) + klog `:3232` fault blocks:

| rung | content | sha256 (12) | size | verdict |
|---|---|---|---|---|
| L0 | minimal ET_DYN, NEEDED libkernel only, custom start, no libc | `e54dc16dc3af` | 69,832 | died |
| L1 | L0 + one empty `.init_array` ctor | `d1bf3da7c912` | 69,896 | died |
| L2 | L1 + ctor calling libkernel open/write imports | `ba0a9dfc2ffb` | 69,864 | died |
| L3 | L0 + full OpenOrbis static libc (`__libc_start_main` from libc.a) | `5c1258b1447c` | 87,704 | died |
| L5 | L3 + 20 MB static BSS (layout test) | `270535365310` | 87,736 | died |
| L4 | v2 sources, Mesa/GLSR stripped, stub `vk_icdGetInstanceProcAddr` | `16099108734b` | 88,528 | died |
| L4b | v2 sources + full Mesa (reproduction of sealed v2 recipe) | `7c9bd6cf2fac` | 20,672,112 | died |
| L0-npie | L0 as ET_EXEC (`-no-pie --image-base=0x400000`), PT_DYNAMIC present | `b8e0aeb29941` | 69,688 | died |

Fault lines (klog, verbatim pattern): L0–L5/L4 → `signal: 11 (SIGSEGV)` / `page fault (user read instruction, protection violation)` / `fault address == rip == BrT == 0x200000000 + 0x4000 + e_entry` (L0 `0x2000043f0`, L1 `…4440`, L2 `…4490`, L3 `…4310`, L5 `…43e0`, L4 `…5258`). L4b → `user read data, page not present`, fault `0x1`, `rip 0x200005250` (brF `0x200005248`), i.e. control landed inside the huge r-x text and died on a near-NULL read a few instructions in. L0-npie → fault `0x4003f0` (raw link-time e_entry).

## What this settles (mechanism-independent)
- Mesa ctors, OpenOrbis libc/`__libc_start_main`, `.init_array`, libkernel import resolution, the 20 MB BSS/layout, and PIE-vs-non-PIE are all **exonerated** — L0 (70 KB, libkernel-only, custom start) already dies, so none is reached.
- The payload's first instruction at the loader-chosen entry never executes correctly: for every ET_DYN rung the fault is an **instruction-fetch protection violation exactly at the entry RIP the loader set**.
- Only **PT_DYNAMIC-free freestanding statics** (canaries, 920 B → 20 MB) spawn on this loader. Confirmed on both the pre-reset (`736b61ea…`) and restored (`dcce7db3…`) builds → not a regression, an inherent limitation of this loader's dynamic-payload path.
- Consequence: the sealed `vk_icd_probe_v2.bin`/`v3.bin` can never write `probe_out.txt` on this loader, so the whole "v2 passed at 21:20:41Z via :9090 boot lane" line stays suspect and the FPKG lane is **not** the fix either (the failure precedes any app-context question).

## Mechanism: OPEN — two live theories, discriminator running
Source read of `elfldr-nxg@master` `source/ps4/elfldr.c`: `r_rip = ctx.base_addr + ehdr->e_entry - ctx.min_vaddr`, `base_addr = pt_mmap(pid, 0, …)`, `min_vaddr` from PT_LOAD `p_vaddr` (0 for these link.x layouts). `p_offset` never enters that expression.
- **A (worker):** the `+0x4000` is `p_offset` of the first PT_LOAD double-counted somewhere in the entry path.
- **B (COS):** `base_addr` simply came back as `0x200004000` (libkernel occupies `0x200000000`), so the entry RIP is self-consistent and the real defect is in **mapping/protect or the dynamic-injection path** — the entry page is not executable when the child is released (klog shows the child hitting the int3 at entry+58, which implies the page *was* executable earlier).
Discriminator (worker `deleg_614861ab`, ≤2 pushes, no loader rebuild): relink L0 with first-PT_LOAD `p_offset` 0x4000→0x10000, `p_vaddr`/`e_entry` unchanged. Fault RIP shifts by exactly +0xC000 → A; unchanged → B.

## No loader rebuild/swap authorized
Patch depends on A-vs-B and loader swaps are Tier-1 with a hard-reset precedent. Interim rule for any payload work on this console: **PT_DYNAMIC-free freestanding statics only**.

## Ledger state
`the-federation` trunk `origin/trunk` = `ddb744f`; this entry sealed and committed after promote, verify all-clean. Ladder binaries/sources retained on ATLAS `/home/atlas/mkw-ps4/ladder/` (COS independently re-read L0/L4b headers: first PT_LOAD `p_offset 0x4000`, `vaddr 0x0`, `e_entry 0x3f0` / `0x1248`, PT_DYNAMIC present — consistent with the table above).
