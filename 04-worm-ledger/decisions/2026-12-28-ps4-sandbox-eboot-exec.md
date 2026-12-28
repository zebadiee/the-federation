---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
---
# 2026-12-28 — Signed eboot executed offline (Unicorn sandbox); syscall-number defect caught; pkgs re-staged

All evidence below is from real runs on ATLAS (`~/mkw-ps4/`, `~/mkw-ps4/sandbox_exec/`), zero TV actions
at the time of execution. No console install/launch was performed by this session.

## Sandbox harness
- `create-fself` payload extracted from the staged containers: `fpkg6.oelf` / `fpkg7.oelf` —
  e_type `0xFE10`, entry `0x1a70` / `0x8e0`, **RELA 0**, UND 0 (null only); container code chunk
  (file `0x780`, 0x4000 B) and param chunk (`0xc7e0`, 0x7c B) byte-match the `.oelf` regions;
  embedded ELF header at container `0x120` == `.oelf` head.
- **The authoritative load plan is the SELF segment table** (0x20-byte entries at file `+0x20`;
  kind u16 ∈ {0x0004, 0x2804}, phdr-type u16 at +2, u64 off/fsz/msz at +8/+0x10/+0x18):
  type `0x00` → vaddr 0 R-X, type `0x10` → vaddr `0x4000` RW, type `0x20` → vaddr `0xc000` RW.
  The embedded ELF phdrs (copied to the stack by the kernel; AT_PHDR points there) are VESTIGIAL:
  they list only 2 LOADs and **omit the `0x4000` RW GOT region**. A harness that maps from phdrs
  alone leaves the GOT unmapped and fails spuriously. ELF phdr `p_flags` is at phdr offset +4.
- Substrate choice: a native ptrace/loader harness was built and **disqualified** — the eboot is
  non-PIC (absolute 32-bit addressing, e.g. `movl %eax,0xc050`) and the host's
  `mmap_min_addr=65536` makes a true 0-based load impossible in-process; qemu-user is subject to
  the same limit (and absent on ATLAS). Executed instead on **Unicorn** (`~/pyuc` venv,
  unicorn 2.1.4, `~/mkw-ps4/sandbox_exec/orbis_uc.py`): real TCG execution at real vaddr 0,
  enforced per-page prot, FreeBSD exec stack (auxv AT_PHDR=3/PHENT=4/PHNUM=5/PAGESZ=6/ENTRY=9),
  FreeBSD syscall-ABI shim (CF(eflags bit0)=error, rax=errno; paths remapped into a local dir).
  Fidelity limits: shimmed syscalls (not the Orbis kernel), synthetic pid, `fork` refused
  (ECHILD), and Unicorn TBs must be invalidated (`uc.ctl_remove_cache`) after runtime mprotect.

## Critical defect found offline (the reason the staged builds were known-dead before any re-run)
The v6/v7 builds carried **Linux syscall numbers** in the PS4 branch: `open=2, write=1, mkdir=83`.
Under the FreeBSD/Orbis ABI (nxg SDK `include/freebsd/11.4/sys/syscall.h`:
`write=4, open=5, mkdir=136`, with `exit=1 fork=2 read=3 close=6 getpid=20 kill=37 mprotect=74`)
those numbers mean: `mkdir(83)` → ENOSYS, `open(2)` → **fork**, `write(1)` → **exit(0)** —
zero output files with a silent clean exit. Observed exactly that when emulating the recovered
staged eboot (pulled from `pull6.pkg` inner PFS, sha `a4f4943c…`). Byte-level fingerprint of the
dead vs fixed eboot immediate sites: DEAD `{0x1×2, 0x2, 0x20, 0x4a, 0x53}` vs
FIXED `{0x1, 0x4, 0x5, 0x20, 0x4a, 0x88}`. Caught **before any TV cycle**; sibling class of the
CE-34878-0 zero-output rule: zero output ⇒ wrong pre-conditions (ABI/link/load), never logic.
Fixed sources rebuilt and re-signed: `eboot_6.bin` sha256 `055620da66e4be367fcb2194692ec50afa041712cb4dff0b8193f97f2a343850`,
`eboot_7.bin` sha256 `ed7f045df1e9251621472f8f52c4e6beec3d838f5e106e7bb2f92173ac79af3c`.

## Experiment matrix (real signed bytes under Unicorn)
| run | outcome |
|---|---|
| R1 v7 control (fixed SELF, merged prot) | `L01 ENTRY mode=7 … open_fd=3` written, **exit(0)** |
| R2 v6 ladder (fixed SELF, merged prot) | full ladder to **`L99 DONE`**; entry bytes `e9 03 00 00 00` (the `jmp _start_ps4_c`) prove entry-page X; live phdr walk; `MP1 ret=0`, `MP2 ret=0` |
| R3 staged (dead) eboot | mkdir→ENOSYS(83), open→fork refused, exit(0) with **zero files** — defect reproduced |
| R4 entry page forced R-only | `UC_ERR_FETCH_PROT` at entry `0x1a70`, zero files = "crashes before any code" signature |
| R5a pre-sign 4-LOAD shared-page, **OR-merged prot (fix 3138829)** | full ladder → DONE (fix validated on the fault geometry) |
| R5b same bytes, **per-segment last-writer-wins prot** | `UC_ERR_FETCH_PROT` at `0x1a70`, zero files — **the elfldr page-flag bug reproduced offline** |
| R6 mprotect policy-fail (EPERM) | `MP1 ret=-1 MP2 ret=-1`, still `L99 DONE` — negative-code report format established |
| R7 Probe5 PIE under LWW | `UC_ERR_FETCH_PROT` at `0x1080`, zero files — Probe5 failure signature reproduced offline |

## What the sandbox proves vs what stays console-only
Sandbox-proven: entry-page X of the signed image; auxv/phdr-walk correctness; merged-prot
arithmetic fixes the shared-page geometry; mprotect return semantics incl. EPERM formatting;
ladder line-ordering; syscall-number correctness. Console-only: GoldHEN/Orbis SELF auth and
FPKG-i acceptance of these title IDs, the real kernel's AT_PHDR copy and prot policy, real errno
values imposed, and CE-code presence against these exact bytes.
**Verdict:** the console's only remaining unique question is whether the real Orbis/GoldHEN chain
accepts these exact signed bytes **and whether its exec report matches `L99 DONE` line-for-line**.

## Re-staged under the PKG VET GATE (supersedes the earlier 7cfbaf2e/e7967445 staging)
Dead pkgs deleted from `/user/data/pkg/` (DELE, LIST-confirmed; Probe4/4b and everything else
untouched), then rebuilt through the same LibOrbisPkg path and staged with plain names:
- `MKWV00006` — `[MKWV00006] MKW VK Probe6.pkg`, 6,619,136 B,
  sha256 `330daeb893447eeb597bd32bbabb2397948833e6d4a06d52da15296a190cd740`
- `MKWV00007` — `[MKWV00007] MKW VK Probe7.pkg`, 6,619,136 B,
  sha256 `1fba0be0b314842b5b6eb676f2102648f331ef49ab3222d869257241294cb40b`
Gate evidence: embedded eboot extracted from inner PFS byte-identical to the fixed eboots
(`055620da…`/`ed7f045d…`); SELF-chain + e_type match launch-validated 4b reference (console copy,
pkg sha `ba8a5c36…`, e_type `0xFE10`, entry `0x1348` on R-X page); SFO re-parsed
(TITLE_ID MKWV00006/7, TITLE `MKW Probe6  `/`MKW Probe7  `, VER/APP_VER 01.21, CONTENT_IDs correct);
RETR+sha256 **MATCH** from `/user/data/pkg/` for both. Confidence: probe6 ≈ 90%, probe7 ≈ 95%
(R1/R2 sandbox runs on these exact bytes; sandbox cannot cover GoldHEN auth + real-kernel policy).
Readback after operator install+launch: `/data/MKWPROBE/v2_entry.txt` (Probe6) vs
`/data/MKWPROBE/v7_entry.txt` (Probe7); expected Probe6 tail = `L99 DONE`.
