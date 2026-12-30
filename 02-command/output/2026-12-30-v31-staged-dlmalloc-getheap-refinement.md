# WORM: v31 staged (first-pixel fix build) + root-cause refinement: shared fatal site = dlmalloc get_heap() flexible-mem map with SystemService unloaded

Date: 2026-12-30. deleg_f05031d7 (23 calls). Refines 00420ca.

## Refinement (stronger than "env first-touch")
Both fatal sites (setenv path, radv first-call) share RIP libSceLibcInternal cmp[rdi+0x38] because both route through dlmalloc get_heap()'s flexible-memory map WHILE SystemService module is not loaded. Cure = SMW preload-first ordering (preload sysmodules before ANY heap/env/syslib touch) + os_get_option wrap. Flight evidence will confirm via sysmod rc line + heap/dmem green with SystemService preloaded.

## v31 artifacts (staged, NOT flown — console off, gate respected)
- mkw_boot1_v5.elf 61,260,504 B sha 0fde3b6c98a3…; oelf 66,349,320 B; eboot_boot5.bin 57,041,776 B sha 6d5bbd1bf690…
- PKG IV0000-MKWV00031_00-MKWVBOOT10000031 = 8a904dfc739d… PKG-OK (stage-boot1v5)
- link_boot5.sh LINK_RC=0; import delta v29→v31: NEEDED +6 syslibs (Sysmodule SystemService UserService VideoOut AudioOut Pad); nm hygiene: no UND os_get_option/getenv/setenv; __wrap_os_get_option T returns NULL; autostubs zero shadow defs (count=0).
- Boot order v5: exec → arm_capture → preload_sysmodules(10/11/22/01/24) → GNM runtime load → heap → dmem (prot 0x33) → gamefn → vk ladder → magenta clear → present → flips → END (/data/MKWPROBE/mkw_boot31.txt). Crash-capture retained (RET-chain + StopInfo).

## Open fence
op 2577c2df00d76078de11f467 effect unestablishable from archives (named, not claimed). No harm: all builds verified by reads.

## Flight runbook (when console back)
upload → install 31 → kill → launch → curl mkw_boot31.txt. Expected: sysmod 0/0/0/0/0; gnm_load rc=80020005 EIO acceptable (v30 evidence) unless it blocks enumerate — then mesa-overlay ps4_load_gnm module-list-handles path (prototyped v30f). Titles 27–30 untouched.

## Operator task (still blocking)
Console .177 off: power-cycle → re-HEN → GoldHEN FTP+BinLoader on. Watcher armed (FTP recon).
