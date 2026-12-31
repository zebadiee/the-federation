# rung-4b flights 1-2 — MKWV00053 'BOOT1-SSBO-FORKFIX' (rebuilt ps4-kit fork), 2026-12-31

Task: make descriptor-carrying pipelines usable in the radv-PS4-wsinop fork. Rebuilt the mesa fork
from ps4-kit (mesa 26.0.8 + patches 0001..0034) at ~/r4b-build on ATLAS, reproduced the wsinop
member-patch recipe byte-exactly, linked MKWV00053 (v26e-class SSBO test, sustained-run variant),
flew twice (both flights = SIG11 at pipeline-create), instrumented mid-series.

## Build chain (all on ATLAS, hermetic v27 — v25/v26 chains untouched)
- Fork source: ~/mesa-ps4-r4b/ps4kit/gpu/mesa-patches (0001..0034) over mesa 26.0.8 at ~/r4b-build/src/mesa.
- Cross build: ~/r4b-build/build/mesa2 (meson+cross, clang-21, target x86_64-pc-freebsd12-elf, -D__PS4__,
  -march=btver2). Meson emits THIN archives → converted to fat: ~/r4b_fat.sh → ~/r4b-build/fat/ (libvulkan_radeon.a
  7,014,392 B vs old 7,001,570 B — close parity).
- wsinop recipe RE-FOUND + reproduced: the entire old libvulkan_radeon_wsinop.a delta vs the Oct-18
  libvulkan_radeon.a = exactly 3 bytes: in member wsi_common.c.o at file offset 0x19C, `ff 55 80` → `90 90 90`
  = 3× nop on `call *-0x80(%rbp)` (query_display_device) inside .text.wsi_device_init (reloc-verified).
  Same pattern located byte-identically in the rebuilt wsi_common.c.o; applied → libvulkan_radeon_wsinop27.a.
- Link: link_boot27.sh = v26 recipe with M=~/r4b-build/fat, wsinop27, member-forces
  (radv_sampler, radv_descriptor_pool, vk_framebuffer, vk_physical_device_properties) extracted fresh from wsinop27.
  LINK_RC=0 first try. sign27.sh → mk_stage_v27.py (MKWV00053 / MKWVBOOT10000053 / 01.53) → pkg27.sh PKG-OK.
- Test build: mkw_boot_tail_v27.c = v26e final tail + one change: removed the 2-texture-frame circuit breaker
  (v26d-era line `if (++tex_frames >= 2) tex_ready = 0;`) for the sustained >=500-frame requirement.
  Receipt name mkw_boot53.txt.

## FLIGHT 1 — v27 uninstrumented (elf sha 643da163…, eboot 222a7bfa…, pkg c289f2f4…)
Kill-first (KillApp forceKill=1 on prior app), install accepted (BGFT task 000000dc), launch rv=0x60001B0C.
App Crash reason=0xb (SIGSEGV) within ~5 s; coredump "kick coredump is disabled" on this console.
Receipt /data/MKWPROBE/mkw_boot53.txt pulled RETR x3, sha256 48f01ea9094de5c87c9ad06650c979b0869aa585d76f22b0a86de03a15be4e2e (3/3 identical):

```
MKW-BOOT1v27 build=01.53 title=MKWV00053 boot-ssbo-forkfix
stage=exec pid=102
capture alt=0 modlist=0 reg=0 stopcpu=0
sysmod service=0 user=0 videoout=0 audio=0 pad=0
stage=heap
modwrap GnmDriver not_resident got=33
gnm_load rc=2a h=42 valid=800480690
directmem_size=536870912
directmem_alloc=128 rc=0 base=200200000
stage=gamefn a_in=deadbeef12345678
gamefn f_7003bb17f0 x0=788 x8=788 want=788 match=1
stage=vk_icd_pfn pfn=0 wsi=41e610
icd entries ci=1317e80 enum=13186c0
vk_instance rc=0 inst=9000003f0
radv: try_create
radv: vk_physical_device_init = 0
radv: winsys_create
modwrap GnmDriver not_resident got=33
radv/ps4: GPU address windows 4000000000 (16 GiB), 4400000000 (32-bit)
radv/ps4: virtual query check ok (0: [20007c000, 20008c000) offset 10000 direct 1, expected [20007c000, +10000) offset 10000)
radv/ps4: EOP event queue 0, sceGnmAddEqEvent 0
radv/ps4: SceGnmGpuInfo area 0 ('')
radv/ps4: fault capture: core dump handler ffffffff, GPU exception event 0, stop info -/-
radv/ps4: device initialized
radv: ac_query_gpu_info = 0
mesa: shader cache off (no folder: MESA_SHADER_CACHE_DIR unread, or the folder not made)
mesa: shader cache off (no folder: MESA_SHADER_CACHE_DIR unread, or the folder not made)
vk_physdevs n=1
gnminfo ok dev=AMD Liverpool (PS4) (RADV BONAIRE) vendor=1002 id=9920
queue fam=0 n=1 flags=f
radv/ps4: bo 2 mapped GPU read-only at 43fffc8000
radv/ps4: bo 3 mapped GPU read-only at 44fffec000
radv/ps4: bo 4 mapped GPU read-only at 43fffa4000
vk_device rc=0 dev=90005c400
surface rc=0 surf=900072730
caps rc=0 1920x1080 min=2 max=3
[wsi] videoout stubs bound (open=80046aad0 flip=80046b8a0 hide=8007d8f30)[wsi] vo_open rc=4e110100 handle=1309737216[wsi] img 0 va=43ff600000 pitch 1920 memtype 3[wsi] img 1 va=43fec00000 pitch 1920 memtype 3[wsi] swapchain of 2 images 1920x1080 pitch 1920, buffers 0+, flip 1swapchain rc=0 sc=900070a40
swapchain_images n=2
mesa: shader cache: 0 found, 1 not (?)
radv/ps4: submit 1: 3 IBs (first 200092020, 32 bytes) = 0, GPU completed 0, 0 memory writes checked, 0 disabled
cmd rc=0 submit rc=0
acquire rc=0 idx=0
[wsi] flip 1 of buffer 0 (GPU-side)present rc=0 flips=1 videoout ok
loop win0=43ff600000 pitch=1920 sz=8294400
resstat rc=0 1920x1080 pane 1920x1080 refresh=3 flags=0
gna00 renderpass rc=0 rp=90012da10 linear->present DONT_CARE/STORE
gna00 img=0 view rc=0 90012dc80 fb rc=0 90012d840 cb rc=0 90012df00
gna00 img=1 view rc=0 900133d90 fb rc=0 900134010 cb rc=0 900134080
gna00 vs rc=0 vs=900139f10 ps rc=0 ps=90013a190 words vs=512 ps=312
mesa: shader cache: 0 found, 2 not (?)
gna00 pipeline rc=0 pipe=90013a340 layout=NULL nodesc noattrib novs no-blend no-depth
gna00 gpu_ready=1 raster_ready=1 nimg=2
gnm00 gnm=42 psub=8004811b0 pdone=800481720 src=208200000 ib=208400000
gna00 tex img rc=0 img=90013eae0 linear 256x256 sampled+dst
gna00 tex memreq sz=262144 align=256 bits=2d mt=2
gna00 tex mem rc=0 mem=900127cf0 map=43fe840000 mt=2
gna00 tex bind rc=0 off=1835008 rowpitch=1024 va=43fea00000
gna00 sampler rc=0 smp=90013e7f0 dsl rc=0 dsl=90013e880 nearest clamp
gna00 pl rc=0 pl=90013af30 pool rc=0 pool=90013b1b0 sets rc=0 set=90013b268
gna00 texbuf rc=0 buf=90013b360 bind rc=0 off=1835008
gna00 texssbo rc=0 buf=90013b360 desc_written=1
radv/ps4: submit 3: 3 IBs (first 200092060, 32 bytes) = 0, GPU completed 2, 0 memory writes checked, 0 disabled
gna00 tex barrier alloc=0 end_rc=0 submit_rc=0
gnm00 tex_dma rc=0 done_rc=0 op=0x11 size_dw=65536 dst=43fea00000 src=208200000
gna00 tex DMA ACCEPTED - checkerboard now resident at tex VA
gna00 tex vs rc=0 vs=90013fee0 ps rc=0 ps=90013cdb0 V51VS+SSBOPS vs=512 ps=1012
mesa: shader cache: 0 found, 3 not (?)
FAULT sig=11 code=1 addr=40
FAULT rip=1395fb3 rsp=7eeff70c0
RET 0 = 1010101
RET 1 = 1010101
RET 2 = 1010001
RET 3 = 1322c10
RET 4 = 1396af0
RET 5 = 18c3f59
RET 6 = 134dea8
RET 7 = 7060504
RET 8 = 1cdc0de
RET 9 = 1248e0e
RET10 = 62321f
RET11 = 18c4119
RET12 = 12b9382
RET13 = 126da0b
RET14 = 126c1dc
RET15 = 1269794
RET16 = 188bf43
RET17 = 14e18f2
RET18 = 14e6e82
RET19 = 1ef2a69
RET20 = 126eec2
RET21 = 126ec88
RET22 = 1246aa1
RET23 = 126e5d1
END(fault)
```

## FLIGHT 2 — v27 + PS4_TRACE checkpoints (ps4kit/gpu patch-0004 mechanism, ac_ps4_trace)
Traces added at: radv_fill_shader_info_ngg (use_ngg), radv_pipeline_compile per-stage (NGGGATE/PRELAY/POSTLAY/PREIO/POSTIO),
ac_nir_repack_invocations_in_workgroup ENTRY, all 3 repack call-sites (lower_ngg.c, lower_ngg_gs.c x2).
pkg 04b27d1e…, eboot b1cafb89…, elf bb5e1a78… Kill-first, install (task 000000de), launch rv=0x60001D0C, same SIGSEGV.
Receipt RETR x3 sha256 0e9f4cddca0f9b0983394c235924fd450f92e1c54d22f788029451635f801459 (3/3 identical) — key trace region:

```
...
mesa: shader cache: 0 found, 1 not (?)
4bFILLNGG use_ngg=0
4bNGGGATE stage=0 is_ngg=0 cull=0
4bPRELAY stage=0 sets=0
4bPOSTLAY stage=0
4bPREIO stage=0
4bPOSTIO stage=0
4bNGGGATE stage=4 is_ngg=0 cull=0
4bPRELAY stage=4 sets=0
4bPOSTLAY stage=4
4bPREIO stage=4
4bPOSTIO stage=4
...
gna00 pipeline rc=0 pipe=90013a340 layout=NULL nodesc noattrib novs no-blend no-depth
...
gna00 tex vs rc=0 vs=90013fee0 ps rc=0 ps=90013cdb0 V51VS+SSBOPS vs=512 ps=1012
mesa: shader cache: 0 found, 3 not (?)
FAULT sig=11 code=1 addr=40
FAULT rip=1396033 rsp=7eeff70c0
...
END(fault)
```

(FULL identical prologue to flight 1 above; only difference = the 4b* trace lines and rip.)

## Findings vs previous state (strictly more than v26d)
1. Mesa fork rebuilt from source on ATLAS and LINKS CLEAN into the existing app chain (first time the
   fork has been rebuildable; the shipped wsinop .a is now reproducible: sole delta = 3-byte nop of
   `call *-0x80(%rbp)` (query_display_device) in wsi_device_init, wsi_common.c.o off 0x19C).
2. v25-class raster substrate PRESERVED on the rebuilt fork (NULL-layout pipeline rc=0, EOP
   'GPU completed', present rc=0 in both receipts) — regression-safe foundation confirmed.
3. THE CRASH IS STILL THERE on ps4-kit 0001..0034 — deterministic SIG11 addr=0x40 inside
   vkCreateGraphicsPipelines, ONLY for modules that actually use descriptors (SSBO/CIS);
   layout-with-sets + non-descriptor shaders passes (v26d) — reproduced.
4. 'ac_nir_repack_invocations_in_workgroup' attribution DISPROVEN: use_ngg=0 (traced), NGG passes
   never run, repack ENTRY trace never fires, yet rip lands at exactly repack+0x7d3 in BOTH new
   builds (and +0x423-ish region in old builds) — the reported rip is a wild-indirect-control-flow
   landing (handler also mis-reports: rip lands mid-instruction; consistent with a jump into the
   MIDDLE of the repack loop body: the load `mov 0x18(%regN)` there yields addr=0x40 iff N=0x28,
   matching the recorded sig=11 addr=0x40 exactly). i.e. CORRUPTION-DRIVEN: an indirect call/jump
   computed from a NULL/0x28-based pointer in the descriptor-using pipeline-create window
   (between pipeline-cache lookup miss and any per-stage compile pass — the failing pipeline emitted
   ZERO compile checkpoints; FILLNGG also never printed) redirects into ac_nir.c code.
5. Crash window pinned: between 'mesa: shader cache: 0 found, 3 not (?)' and radv_fill_shader_info_ngg
   — i.e. inside radv_graphics_pipeline_init BEFORE per-stage compile:
   import_graphics_info → radv_generate_graphics_pipeline_state → vk_graphics_pipeline_state_fill /
   radv_graphics_pipeline_import_layout / layout_hash / radv_pipeline_stage_init (layout!=NULL branch first
   exercised exactly when sets>=1 → matches v26d-vs-4b crash trigger).

## Next named step (single)
Diagnostic pkg READY to fly (no console changes needed): stage-boot1v27 sha 7e4c7660843767b74bdf626d42b5ed49caabec9e284cdf585d4c1289ab0f70a1
adds checkpoints GPC-0 import_info / GPC-1 genstate-enter / GPC-2..3 genstate / GPC-4 compile-call / STAGEINIT stage+sets.
One flight (`ssh atlas 'bash ~/sandbox-0107/flight53.sh a'` then `'b'`, then RETR /data/MKWPROBE/mkw_boot53.txt x3)
will name the exact crashing call; then the fix is a 1-2 line guard at that call site (likely in the
vk_graphics_pipeline_state_fill → vk_object_base path on the util↔radv ABI seam, or in import_layout).
Hypothesis to test first: vk_graphics_pipeline_state_fill (libvulkan_util, rebuilt) vs radv struct-layout
mismatch OR device->vk vk_object_base canary handling on orbis allocator → wild jump.

## Addendum — RET-stack symbol map (offline, flight-2 ELF sha bb5e1a78)
RET4=1396b70 = ac_nir_lower_phis_to_scalar_cb +0x0 (function START = fake return addr — confirms the
repack-region rip is not a legitimate call frame). RET3/6/9/12-14/20-23 map into aco internals
(aco::add_entry+0xed0, aco::validate_ir+0xf88, select_vs_prolog+0x147e, select_rt_prolog+0x2c21,
lower_branches, chain_branches, emit_vop3/mimg, fix_branches, insert_code) — consistent with STALE
frames from pipeline #1's completed ACO compile lying below the shallow crash frame, NOT proof that
ACO ran for the failing pipeline. Conclusion unchanged: wild indirect jump; crash window
[cache-lookup .. radv_fill_shader_info_ngg], first-per-call sites there = import_graphics_info,
vk_graphics_pipeline_state_fill (util), radv_graphics_pipeline_import_layout (FIRST code in the whole
fork that dereferences set[] when sets>=1 on descriptor modules — v26d ran it once and died later;
v27 crashes inside here with SSBO modules), radv_pipeline_stage_init.
NOTE ON BUDGET: 2/2 flights consumed (both v27 verification; #2 was the sanctioned tweak re-fly).
No third flight taken. Diagnostic pkg for the naming flight is pre-built and staged.

## Console state after
- Parked at menu: AppFocusChanged [MKWV00053] -> [NPXS20001] after flight-2 crash (klog-verified); NO app running.
- Tiles: MKWV00048..52 untouched, MKWV00053 installed (flight-2 build). Nothing uninstalled, no console restart.
- No GPU wedge this series (crash is CPU-side; ring never touched by the failing path).

## Artifacts (ATLAS ~/sandbox-0107 unless noted)
- mkw_boot_tail_v27.c, join_boot1_v27.py, link_boot27.sh, sign27.sh, mk_stage_v27.py, pkg27.sh, v27gen.py
- ~/r4b_fat.sh (thin→fat converter), ~/r4b-build/fat/libvulkan_radeon_wsinop27.a (nop-patched rebuilt set)
- ~/r4b_tracepatch.py + ~/r4b_trace3.py + fixes r4b_fix5.py (source in ~/r4b-build/src/mesa, backups /tmp/bk_pipeline*.c)
- flight53.sh / flight53a.py / flight53b.py; receipts /tmp/r53_[123].txt (flight1), /tmp/s53_[123].txt (flight2)
- Old chain + old .a fully intact (v25/v26 chain linkable against original libvulkan_radeon_wsinop.a — unchanged).
