---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-entry-math-exonerated.md
---

# PS4: loader entry math exonerated (theory B) — payload entry page is present but non-executable; static-relink shortcut is dead

Refines [[2026-12-28-ps4-etdyn-entry-segv-ladder]] (which left A/B open). No earlier entry altered.

## Discriminator (worker `deleg_614861ab`, 2 pushes, console healthy, loader untouched)
Three L0 variants, all faulting at the **identical** rip `0x2000043f0`:

| variant | 1st LOAD `p_offset` | 1st LOAD `p_vaddr` (=min_vaddr) | `e_entry` | fault rip |
|---|---|---|---|---|
| `l0.bin` | `0x4000` | `0` | `0x3F0` | `0x2000043f0` |
| `l0_offshift.bin` (`78435e86…`, 118,984 B; byte-level ELF rewrite, first-segment image byte-identical, readelf clean) | `0x10000` (+0xC000) | `0` | `0x3F0` | `0x2000043f0` (Δ **+0** ) |
| `l0_minv.bin` (`e74ad718…`, 69,832 B; `.text` placed at `0x200000` in a link.x copy) | `0x4000` | `0x200000` | `0x2003F0` | `0x2000043f0` (Δ **+0**) |

Theory A (p_offset double-count) predicted `0x2000103f0` — not observed. Theory B (`rip = ctx.base_addr + e_entry − ctx.min_vaddr`, `base_addr` = child `pt_mmap` landing, stably `0x200004000` above libkernel at `0x200000000`) predicts the observed rip for **both** variants, including exact cancellation of the `min_vaddr` shift. **B wins.**

## Consequences
- The fault reason is `user read instruction, protection violation` at the **correct** entry → the entry page is **present but not executable** when the child is released (contrast L4b's `page not present` data fault). Defect lives in the `PT_DYNAMIC` path's map/protect (or segment-base) handling in `elfldr.c` (`pt_copyin` / mprotect loop / dynamic-injection ordering), **not** in entry computation. Do not patch the entry formula.
- Static-relink shortcut **dead**: OpenOrbis `libc.a` needs `libkernel.so` glue, so a `PT_DYNAMIC`-free v2-class probe needs raw-syscall shims for ~20 symbols (13 `sceKernel*` incl. `LoadStartModule`, `AllocateDirectMemory`, `ReserveVirtualRange`, `Dlsym`, plus `access/clock_gettime/close/dup/getpid/mkdir/read/sched_yield/stat/unlink/write`). One attempt logged (`l6_link.log`), not pursued.
- Fastest remaining paths, in order: (1) read the fault-time `vm_map` from the console's own core dump (`/user/data/sce_coredumps/NPXS20998_*/….sorbisdmp`, RETR via FTP `:2121`, read-only) to pin the exact prot/base mismatch → one-line loader patch; (2) launch-validated debug-SELF FPKG lane, which bypasses this loader path entirely.

## Artifacts
ATLAS `/home/atlas/mkw-ps4/ladder/`: `l0_offshift.bin`, `l0_minv.bin`, `elf_shift.py`, `l6.c`, `l6_shim.c`, `build_l6.sh`, `l6_link.log`; klogs `/tmp/klog_{l0x,l0minv}.txt`. Console coredumps (firmware-generated, untouched): `/user/data/sce_coredumps/`.

## Ledger state
`the-federation` trunk: previous entry `827f5b9` (pending push) + this one, promoted (`fed promote` → 444) and verify clean.
