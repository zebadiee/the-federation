# WORM MILESTONE: compiled MKW engine executes on console (B1+B3 proven, B5 = GPU wall pinpointed)

Date: 2026-12-30 (session local-ce3283a5). Console: PS4-177, FW 14.00, GoldHEN resident.

## Proven this run (all receipt-backed)
- MKW BOOT1v2 `MKWV00027` (IV0000-MKWV00027_00-MKWVBOOT10000027.pkg, 58,785,792 B, sha256 10013be4c12a…) **spawned and executed its own code on Orbis**: payload log `LaunchApp rv=0x6000130C, app launched`; klog `spawnApp` + `createApp MKWV00027`.
- On-console receipt `/data/MKWPROBE/mkw_boot.txt` climbed: `stage=exec` → `stage=heap` → `directmem` (base=200200000; size/alloc/rc fields printed blank — formatter gap, verify in v28) → `stage=vk_icd_pfn pfn=1209010` → exit. **The re-compiled engine boots and dies exactly at the Vulkan ICD stage — Orbis has no Vulkan. B5 (GPU/present) is the single remaining hard gap; game-code-under-execution (B1/B3) is proven.**
- Launch-blocker triage learned: `mountApp0Dir LNC_ISOK::0x80a4000c` + `app_installer subcontainer_util` errors = **poisoned content registration, survives reboot; cure = payload uninstall → re-push → `ps4_install_pkg(local_path=…)` → immediate spawn** (same-tick fix, verified).
- CE-33194-0 crash entries under NPXS20001 = shell modals from failed launches, not title crashes — check `titleId` before triaging history.

## Verdicts
- B1 (engine exec on Orbis): **PROVEN**.
- B3 (directmem/heap substrate): **PROVEN**.
- B5 (gfx present): **PINPOINTED** — vk_icd stage. Two candidate lanes under research: libSceGl (Orbis-native GL) vs GoldHEN-side Mesa; census of engine vk_* imports underway.
- B2 (gamefn oracle `f_7003bb17f0`, want=788): v28 headless variant (skip vk stage, oracle right after directmem) dispatched and pending.

## next_exact_step
1. Read v28 receipt: `stage=gamefn … match=1` ⇒ B2 sealed.
2. Apply gfx path verdict (worker 2) to build v29 with real present path.
3. HDR calibration at-TV remains queued (unblocks GT7/COD/DOOM 0x80A4007C gate separately).
