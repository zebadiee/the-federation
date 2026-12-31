# RUNG 5b — CS forensics + recorder-carrier v30 flight → CONSOLE LOSS (BLOCKED)
WORM — 2026-12-31 ~02:40Z. Supersedes nothing; extends 2026-12-31-mkw-rung5-wildjump-kill.md.

## Verdict line
RUNG5b STEP A (offline forensics) COMPLETE: no static smoking gun — set storage is
winsys-gem-backed, 32-bit-window-resident, GPU-read-only mapped, address32_hi contract
self-consistent end to end. STEP C flight 1 (v30 = v28 fixed-SPIR-V tail + always-on fork
flight recorder) LOST THE CONSOLE mid-flight: PS4 192.168.1.177 unreachable ~25 min and
counting (ping, FTP :2121, MCP, payloader :9021 all dead). No receipt RETR, no park.
BLOCKED. Textures NOT unblocked. Console recovery = human/next-cycle step.

## STEP A — static CS forensics verdict (source-level, verbatim)
WHERE descriptor-set storage is allocated (radv_descriptor_pool.c:174-188):
    enum radeon_bo_flag flags = RADEON_FLAG_NO_INTERPROCESS_SHARING | RADEON_FLAG_READ_ONLY | RADEON_FLAG_32BIT;
    result = radv_bo_create(device, &pool->base, bo_size, 32, RADEON_DOMAIN_VRAM, flags,
                            RADV_BO_PRIORITY_DESCRIPTOR, 0, false, &pool->bo);
    pool->mapped_ptr = (uint8_t *)radv_buffer_map(device->ws, pool->bo);
=> pool bo = winsys gem bo (NOT a radv-internal malloc arena), VRAM domain, RADEON_FLAG_32BIT
   => VA served by fork's va32_heap (window2 [0x4400000000, 0x4500000000)), READ_ONLY
   => GPU-read-only PTE via the same ps4_va_op MAP path that maps working CS IBs.
Set base VA (radv_descriptor_set.c:398-400):
    set->header.bo = pool->bo;
    set->header.va = pool->bo ? (radv_buffer_get_va(set->header.bo) + current_offset) : 0;
What the wedged CS carries for a set-bound draw (radv_cmd_buffer.c
radv_emit_descriptors_per_stage, non-GFX12 branch):
    radeon_set_sh_reg_seq(sh_offset, count);   /* SET_SH_REG 0x76 */
    radeon_emit(va);                           /* uint64 -> LOW 32 bits only */
Shader re-join (radv_nir_apply_pipeline_layout.c, address32_hi):
    nir_pack_64_2x32_split(b, ptr, nir_imm_int(b, s->address32_hi));
address32_hi = 0x44 = pdev->info.address32_hi (runtime query) == window2 hi == truncation
partner. Fork's own stale-scanner states the contract (ac_ps4_drm.c ~:2149): 32-bit set
pointers resolve as dev->va32_start + value.
Empirical prior (flight53 receipts, /tmp/retr_1.bin line 32): "radv/ps4: bo 3 mapped GPU as
read-only at 44fffec000" — device-init null_bo ALREADY lives in the va32 window and the ring
runs with it. So "set storage outside GNM-visible window" (COS prime hypothesis) is DISFAVORED
statically: the pool bo takes the identical mapped path; null_bo at 0x44fffec000 proves window2
maps function. Remaining suspects are runtime-value-level (bad dword in the SET_SH_REG payload,
bad SRD inside the set, or non-address mechanism) — NOT statically distinguishable. That is
exactly why the v30 carrier exists: always-on IB+mem+code recorder per submit, retargeted to
/data/MKWPROBE, wedged slots protected from overwrite (seq<=32 cap), va32 alloc/map audit
lines, 5bSETVA checkpoint (reg, pushed dword, address32_hi) in the emit path, SET_SH_REG
decoded lines in gpu-hang.txt.

## CRITICAL correction to prior intel (evidence, verbatim)
sha256sum stage eboot audit:
    2add364ff72d22c82bfed01a4f9382bc4db50edd7a7c86bfcd99590fd19690a5  stage-boot1v29/eboot.bin
    2add364ff72d22c82bfed01a4f9382bc4db50edd7a7c86bfcd99590fd19690a5  eboot_boot28.bin
    7e39264dca3006f96ad856ee3d31a15d90b2b839eb8a051a7b19458733151a6f  eboot_boot29.bin
mk_stage_v29.py:13 pointed eboot= at eboot_boot28.bin. => the "v29" flight flew the V28
binary. The claim "identical wedge across shader variants (v29 const-index included)" is VOID —
the const-index variant never ran. (v28's own flight is genuine: stage-boot1v28/eboot.bin ==
eboot_boot28.bin and mkw_boot1_v28.elf signed into it.) mk_stage_v30.py fixed (eboot_boot30.bin,
sha-verified in stage).

## STEP B — diff carried (fork, rebuilt + hermetic-verified)
ac_ps4_drm.c: (1) recorder gate `!getenv("RADV_PS4_TRACE")` REMOVED — always on; (2) all
/data/Crema/gpu paths -> /data/MKWPROBE (log, flight/, gpu-hang.txt, fault dirs); (3) record cap
seq<=PS4_FLIGHT_SLOTS (wedged slot survives loop); (4) va32-window alloc + map audit ps4_log
lines; (5) hang-dump fopen-failure logged; (6) ps4_walk_ib decodes SET_SH_REG (op 0x76) lines.
radv_cmd_buffer.c: PS4_TRACE preamble + 5bSETVA checkpoint (set#, SH reg, pushed dword,
va64, address32_hi) first 8 emits. radv_shader.c: `if (!nir) return NULL;` hardening after
spirv_to_nir (+5bVTNFAIL trace) — kills the historic addr=0x40 wild-jump class.
Build: ninja meson2 -> fat via r4b_fat.sh; wsinop patch re-applied BYTE-EXACT (3 bytes
ff 55 80 -> 90 90 90 at member offset 412; fresh patched member == v29 member sha path,
cmp clean; backup fat/wsinop27.bak-v29). Chain v30: make_v30_tail.py (v28 tail verbatim,
banner 01.56, NO SPIR-V change), join/link/sign/stage/pkg v30; force27 member-force objects
re-extracted from NEW archive (old moved to force27.bak-v29). ELF sha
7ae0e774cb9c851e604033a6ce0d1c847c2eb90fe9893db1422ac8d959860617; eboot_boot30.bin sha
7f2c62ebcee0f3aee33e7862f95e085f2aa57ec731523e6552810311087fe329; stage eboot sha-verified;
PKG-OK; eboot carries 01.56/MKW-BOOT1v30 strings + all 4 new fork diagnostic strings.

## STEP C — flight 1 record (the anomaly, verbatim console lines)
Install: BGFT task(000000e5) tx stopped (58982400/58982400); "end
sceAppInstaller::AppInstallApp(/user/bgft/task/000000e5)=0x00000000"; 53_present= True.
Launch (~02:13Z): appVer={01.56} (v30 CONFIRMED on metal); "processSpawn... new pid=0x85";
"EXEC /app0/eboot.bin [user], vm#1, dmem#1 <11727223 msec>"; "AppFocusChanged [NPXS20001] ->
[MKWV00053]"; AFTER: running_has_53= True.
~02:16Z first park attempt: MCP socket connect TIMEOUT. ~02:17Z: "No route to host".
From then on through 02:40Z: ping lost on every attempt from two hosts (mac ~20 attempts
incl. 12x60s monitor poll, atlas 2), FTP :2121 RC=28,
nc :9021 (GoldHEN payloader) fails — CONSOLE FULLY DOWN. No kernel klog captured (MCP
capture died with the link). Receipts NOT retrieved; /data/MKWPROBE/flight/* status unknown.
NO power cycle performed (constraint). Console NOT parked (down; impossible).
Escalation note: prior wedge class was app-visible ring wedge with console alive +
self-recover ~100 s. v30 flight produced system-level loss within ~3 min of EXEC. Deltas in
carrier vs v28: recorder file I/O on submit path (32 ib+mem dumps during boot/frame 1),
progress thread, va32 audit lines, walk_ib SET_SH_REG (hang-time only). No new kernel-facing
call added; all derefs guarded by ps4_mapped/ps4_bo_at. Cannot root-cause the loss without
the console/klog. Candidate hypotheses for next cycle: (a) recorder file churn interacts with
BGFT/savedata under wedge teardown; (b) wedge itself escalated to non-recoverable GNM fault
with this fork build; (c) unrelated console/GoldHEN instability. Klog + /data state will
discriminate once console is back.

## STEP D — disposition
PASS/BLOCKED: BLOCKED (flight abandoned; no receipt). Textures unblocked: N.
Named next step: (1) console power recovery (manual; no remote handle exists while down);
(2) on boot: RETR mkw_boot53.txt + /data/MKWPROBE/flight/{progress.log,ib-*.bin,mem-*.bin,
code.bin} + gpu-hang.txt + radv-ps4.log via FTP (retr53_v30.sh staged at ATLAS sandbox-0107
area, /tmp copy on this host: cache/scratch/rung5b/retr53_v30.sh); decoder staged:
cache/scratch/rung5b/flight_decode.py (IBRC/MEMD parse + SI packet decode); (3) decode
wedged ib-4/ib-5 + mem set-dump -> name trigger from REAL CS dwords vs ib-1/2/3 baseline
diff; (4) targeted fix (flight 2 budget intact — flight 1 consumed by anomaly, so if
recovery+RETR yields the dump, flight 2 carries the named fix; if console lost without
dump, next flight = re-capture with recorder, still hypothesis-killing, not spam).

## Artifacts
ATLAS ~/r4b-build/src/mesa fork (patched, backups /tmp/bk_ac_ps4_drm.c /tmp/bk_radv_cmd_buffer.c);
fat/libvulkan_radeon{,_wsinop27}.a + libamd_common.a (02:07Z) + wsinop27.bak-v29;
sandbox-0107: mkw_boot_tail_v30.c, mkw_boot1_v30.elf/.oelf, eboot_boot30.bin,
stage-boot1v30/IV0000-MKWV00053_00-MKWVBOOT10000053.pkg (installed on console at loss),
mk_stage_v30.py (eboot fix), flight53a.py repointed to stage-boot1v30, make_v30_tail.py.
This host cache/scratch/rung5b/: make_v30_tail.py, retr53_v30.sh, flight_decode.py,
fork-amd/ mirror (patched). Console state at loss: app MKWV00053 running then system down;
tiles 51/52/53 intact at install check.
