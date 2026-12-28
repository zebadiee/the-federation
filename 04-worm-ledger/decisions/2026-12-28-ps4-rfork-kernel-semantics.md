---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-rfork-kernel-semantics.md
---

# PS4: rfork correction — the shim's plant slot was self-consistent; the actual defect is that the PS4 (FreeBSD-9 lineage) `sys_rfork` ignores the stack argument, so the child returns on the parent's stack and falls into the parent's spawn flow

Supersedes the *mechanism* claim in [[2026-12-28-ps4-rfork-shim-rootcause]] (immutable; its disassembly evidence and the image-base-0x4000 rule stand and are reused here). The page-flag root cause in [[2026-12-28-ps4-pageflag-rootcause]] remains independent and untouched.

## What the "wrong plant slot" hypothesis got wrong
Register trace of `/home/atlas/stage/elfldr-fix3.elf` (501,008 B, sha256 `aa64c5fca568ec12811a6db4385ddf061ba1ba9ba36edd97d7741255d4b8fab4`, launched 14:21Z, crashed `rip 0x0 BrF 0xf9d3 BrT 0x0`) shows the plant base and the syscall's stack argument are loaded from **the same spilled slot**, i.e. the two are self-consistent:
```
a801: mov 0x20(%rsp),%rax     ; rax = stack
a806: sub $0x10,%rax          ; rax = s = stack-16
a80a: mov %rax,0x8(%rsp)      ; spill s
a80f: mov 0x8(%rsp),%rax      ; reload s
a81b: mov %rcx,0x58(%rax)     ; plant tramp at [s+0x58]
a823: mov 0x8(%rsp),%rdx      ; syscall stack arg = same s
```
Additionally `__syscall@b830` is a varargs shim that spills `rsi..r9` and loads args from `rsp-0x60 + off` (8→rdi, 16→rsi, 24→rdx, 32→r10, 40→r8, 48→stack): for `rfork` the child stack pointer travels in **arg2 = rsi** (entry `rdx`), while `rdx` = 0. So moving the plant from `[s]` to `[s+0x58]` did not change which slot is popped; it only changed what that slot happened to contain (garbage `0xfc01` → zero).

## Mechanism actually supported by the evidence
Stock FreeBSD-9 `sys_rfork` (PS4 kernel, `kern_fork.c` lineage) calls `fork1(td, flags, 0, &p2, NULL, 0)` and has **no RFCFORK-style stack switch** in the PS4 `RF_*` flag set: the child returns `rax = 0` **on the parent's stack**, exactly like `fork()`. Consistent with every capture: no `rfork_child_tramp` marker ever prints, the child (pid 0 path) falls through into the parent's spawn flow (leading to the kevent-fail / `kill(0, SIGKILL)` process-group death), and `BrF` is always the `__syscall` `ret` (+ base `0x4000`) because that `ret` executes in the **parent**, not the child.

## Artifact under test: `elfldr-fix4.elf`
Dual-mode `rfork_thread` in `/home/atlas/elfldr2-build/inc/libc_overlay.c` (backup `libc_overlay.c.orig-20261228`), mutually exclusive at runtime:
- **T1 (if SCE patched in a stack switch):** `child_rsp = stack - 0x58`, plant `&rfork_child_tramp` at `child_rsp + 0x58` (lands on the first word of the caller's block), pass `child_rsp` as the syscall stack arg — single variable, single spilled slot.
- **T2 (stock-9 semantics, the branch the evidence favours):** after the syscall, `if (r == 0) { rc = func(arg); exit(rc); }` — routes the child without any stack switch.

Static gates passed on the built ELF: plant `a829: mov %rcx,(%rax)` with `a80f/a814` recomputing the same base, syscall arg `a84e: mov 0x20(%rsp),%rdx` from that same slot; epilogue `ba4f: add $0x58,%rsp; ba53: ret` (NN = 0x58); `nm` `rfork_child_tramp = 0xa8d0` and the planted value is `&rfork_child_tramp` with a compiled read-back assert (`a831 mov (%rax),%rax; a83b cmp %rcx,%rax`); page-flag OR-merge still compiled in (`141a/1440: or %edx,%ecx; 1442: or %ecx,%eax`).

Artifact: **501,224 B**, sha256 **`39532ea1310ac515f4a1e5350f03e048df48d70b478d9228bb3e84159fb080f5`**; staged 14:37Z to `ftp://192.168.1.177:2121/data/payloads/elfldr-fix4.elf` and `/mnt/usb0/PAYLOADS/elfldr-fix4.elf`, RETR-verified **MATCH** on both paths (COS re-listed both at 14:38Z). Nothing renamed, overwritten or deleted.

## Known-unknown for this run (read the outcome this way)
If T2 is the live branch, expect `:9021` to bind and the child path to print nothing unusual. If the kernel does switch stacks, T1 covers it. A third outcome is possible and must not be misread as success: if `rfork` flags are rejected outright the syscall returns an error (`r < 0`) and neither branch runs. Also unresolved: `rfork_shim.c` in the **socksrv** link still calls `syscall(261, ...)`, and 251 is rfork — that lane is independently suspect and was deliberately not touched.
