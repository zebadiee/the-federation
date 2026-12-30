# WORM: v44–v46 — GPU named on receipt (AMD Liverpool RADV BONAIRE), VideoOut killer = EEXIST auto-load; fix = SFO AttributedLibs drop. Menu tidy 19/25 done; console down again.

Date: 2026-12-30. deleg_c04f5d41 (60 calls). Refines 1b34866.

## Flight facts (receipts x3 identical)
- xvfmt formatter bug found: case 's' never set nfree → ALL %s printed empty (had been masking dev names, modwrap lines). Fixed v45.
- v45 receipt: dev=AMD Liverpool (PS4) (RADV BONAIRE) vendor=1002 id=9920, vk_device rc=0, surface rc=0, caps 1920x1080 — all green to swapchain rc=-3.
- **VideoOut killer named:** LoadStartModule libSceVideoOut.sprx → 0x80020002 became **0x80020008 EEXIST** — libSceVideoOut is AUTO-LOADED before main (near-certain: param.sfo AttributedLibs lists it). Kernel refuses second load AND won't hand back the handle; GetModuleList blind to it. Preload-removal attempt (v46) still EEXIST → confirms auto-load.
- **Next fix (v47, ready not flown):** drop libSceVideoOut from SFO AttributedLibs in mk_stage (or probe sceKernelGetProcModuleList for the resident handle). VideoOut family only.

## Menu tidy (operator request) — 19/25 uninstalls accepted
Uninstalled (payload-accepted): MKWV00005,11,20,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37.
Remaining to uninstall: MKWV00038–43 (6). Kept: MKWV00044/45/46 (ladder flights) + ALL 42 non-MKWV titles (user's games/payload loaders/SMW tiles untouched). Verification blocked: console died after MKWV00037 uninstall (VSH crash suspected from uninstall burst — future cleanup: pace uninstalls, verify between).

## Console state + operator task
Hard-off (ARP incomplete, WOL no route). Resume = power on → HEN → mechanical: uninstall 38–43 + verify list + delete our /data/pkg pkgs + fly v47.

## Ladder state
exec✓ heap✓ dmem✓ gamefn✓ sysmod✓ GNM✓ instance=0✓ physdevs=1✓ props/queues✓ device✓ surface✓ caps✓ → [VideoOut handle (EEXIST — fix = SFO attributed-libs)] → register → flip1 (PENDING).
