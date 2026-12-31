# 2026-12-30 mkw_boot52 PHASE-2 RUNG-4 (BOOT1-TEXTURE) — VERBATIM RECEIPTS + VERDICT

## VERDICT: BLOCKED at fallback rung (c). Hardware-sampler ladder exhausted (2 attempts).
## No GPU texture sampling achieved. Console healthy and parked.

### Ladder record (exact rungs fired)
1. HW SAMPLER attempt 1 (v26a): LINEAR 256x256 RGBA8 image + TE-DMA + combined-image-sampler
   descriptor (1 set) + pipeline layout (1 set + 4B push-const) + hand SPIR-V (custom VS UV out).
   -> FAULT sig11 addr=40 rip=13956c3 inside vkCreateGraphicsPipelines (AMD NIR lowering region,
   nm nearest: ac_nir_repack_invocations_in_workgroup+0x423). No pipeline ever created.
2. HW SAMPLER attempt 2 (v26b): same minus push-constant. -> IDENTICAL FAULT (rip=1395653).
   Budget of 2 reached; rung (c) invoked per directive.
3. rung (c) variant 1 (v26c): SSBO typed uint[] + index math PS, STORAGE_BUFFER descriptor.
   -> FAULT rip=1395683 at same pipeline-compile site.
4. ISOLATION probe (v26d): v51 PROVEN vs/ps + 1-set layout + BindDescriptorSets + Draw(6).
   -> pipeline CREATED (gna00 texpipe rc=0), first TEX submit CLEAN (TEX first quad
   end_rc=0 submit_rc=0), then GPU ring wedged: 'GPU hang? waiting for 5, completed 3,
   submitted 28'. Console self-recovered ~105 s later (no power cycle). gpu-hang.txt write
   reported by wsi fork but /data/Crema/ does not exist under FTP anon root (RETR rc=9).
5. rung (c) FINAL flight (v26e, per COS Directive 2): v51 VS verbatim + minimal SSBO-index PS
   (FragCoord int -> uint read of TE-DMA-uploaded RGBA at 43fea00000), layout=1 STORAGE_BUFFER
   binding, Draw(3), no in-loop raw GNM submits.
   -> FAULT rip=1395643 at IDENTICAL pipeline-compile site. SHADER CONTENT IRRELEVANT:
   the wsinop fork's radv_CreateGraphicsPipelines crashes on ANY non-NULL VkPipelineLayout
   carrying a set layout (NULL-call guard addr=40 = NULL struct field deref).

### Named fault chain
sig11 addr=0x40 crash-at-pipeline-compile (rip 13956c3/1395653/1395683/1395643, ±0x80 spread)
-> only survives when layout=NULL (v51 config) BUT then vkCmdBindDescriptorSets-driven
fetch -> first submit ok, GPU ring wedged at submit ~5 ('GPU hang? waiting for 5,
completed 3, submitted 28'). Both descriptor paths (sampler and SSBO) dead in this fork.

### SINGLE NAMED NEXT STEP
Patch the mesa wsinop fork source (atlas ~/smw-build/build/mesa src/amd/vulkan): radv pipeline
layout path — the NULL deref at rip≈0x13956xx sits in the graphics pipeline compile after
radv_create_pipeline_layout (suspect missing ps4-variant setup of the descriptor/pushconst
state, e.g. a NULL shader_args/radv_user_sgpr setup for the PS4 winsys) — then rebuild
libvulkan_radeon_wsinop.a and re-member it (v15 recipe). Do NOT attempt further descriptor
flights against the current .a: they crash (CPU-side) or wedge the GPU ring.

### Artifact hashes (atlas ~/sandbox-0107)
2a25f6374c45d2aa4a1a70dd3ee0731a3a51d7703735c17ba6611a72cd5132b9  stage-boot1v26/IV0000-MKWV00052_00-MKWVBOOT10000052.pkg (final v26e build installed)
49fbaafc511e77c85497aae776dd93cfbe71596eeefaf3af2c73efbd66aee54b  mkw_boot1_v26.elf (v26e)
ba4157d982c446a175d85e888b0f964b084832da5188f21c221c66e1b6f563ed  mkw_boot_tail_v26.c

### RETR integrity
- hang-run (v26d) mkw_boot52.txt x3 byte-identical: 1975f3c78b2df42f85a1320dec4752e6 (5638 B)
- final rung-c (v26e) mkw_boot52.txt x3 byte-identical: ffb4e3a44ac918c816a2af46f022f6b9 (3802 B)

### CONSOLE STATE (end of session)
- No console restart. App MKWV00052 crashed out (fault handler) -> menu focused; klog silent
  (no flip/submit lines) verified twice; ps4_status connected; FTP :2121 + BinLoader :9090 OK.
- MENU-FOCUS VERIFICATION (COS Directive 2 step 1, via MCP lane, NOT flight52.sh): MCP
  ps4_kill_app accepted attempt 2 (forceKill=1); subsequent MCP reads: PS4_LIST_APPS count=51
  seconds=0.8 (clean), PS4_STATUS connected=true, ftp ok '220 GoldHEN FTP server v2.2',
  BinLoader queue busy=false waiting=0, klog port open/no live stream -> no app process,
  system menu focused. ATLAS-side Errno 113 at 23:07 was transient (ATHENA-side ping 0% loss,
  2121+9090 up; retry from ATLAS succeeded 3.8 s later).
- Titles intact: MKWV00048/49/50/51 kept; MKWV00052 installed (final v26e build, pkg sha above).
- Nothing uninstalled. Console parked at menu.

### VERBATIM RECEIPT — hang run (v26d diagnostic; RETR x3 = 1975f3c78b2df42f85a1320dec4752e6)
```
MKW-BOOT1v26 build=01.52 title=MKWV00052 boot-texture
stage=exec pid=86
capture alt=0 modlist=0 reg=0 stopcpu=0
sysmod service=0 user=0 videoout=0 audio=0 pad=0
stage=heap
modwrap GnmDriver not_resident got=33
gnm_load rc=2a h=42 valid=800480690
directmem_size=536870912
directmem_alloc=128 rc=0 base=200200000
stage=gamefn a_in=deadbeef12345678
gamefn f_7003bb17f0 x0=788 x8=788 want=788 match=1
stage=vk_icd_pfn pfn=0 wsi=41e680
icd entries ci=1317a90 enum=13182d0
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
vk_physdevs n=1
gnminfo ok dev=AMD Liverpool (PS4) (RADV BONAIRE) vendor=1002 id=9920
queue fam=0 n=1 flags=f
radv/ps4: bo 2 mapped GPU read-only at 43fffc8000
radv/ps4: bo 3 mapped GPU read-only at 44fffec000
radv/ps4: bo 4 mapped GPU read-only at 43fffa4000
vk_device rc=0 dev=90005bac0
surface rc=0 surf=900071fe0
caps rc=0 1920x1080 min=2 max=3
[wsi] videoout stubs bound (open=80046aad0 flip=80046b8a0 hide=8007d8f30)[wsi] vo_open rc=4e110100 handle=1309737216[wsi] img 0 va=43ff600000 pitch 1920 memtype 3[wsi] img 1 va=43fec00000 pitch 1920 memtype 3[wsi] swapchain of 2 images 1920x1080 pitch 1920, buffers 0+, flip 1swapchain rc=0 sc=900070300
swapchain_images n=2
radv/ps4: submit 1: 3 IBs (first 200092020, 32 bytes) = 0, GPU completed 0, 0 memory writes checked, 0 disabled
cmd rc=0 submit rc=0
acquire rc=0 idx=0
[wsi] flip 1 of buffer 0 (GPU-side)present rc=0 flips=1 videoout ok
loop win0=43ff600000 pitch=1920 sz=8294400
resstat rc=0 1920x1080 pane 1920x1080 refresh=3 flags=0
gna00 renderpass rc=0 rp=9001278a0 linear->present DONT_CARE/STORE
gna00 img=0 view rc=0 9000cac10 fb rc=0 9000ddab0 cb rc=0 9000cae90
gna00 img=1 view rc=0 9000d0a10 fb rc=0 9001276d0 cb rc=0 9000d0c90
gna00 vs rc=0 vs=9000d69d0 ps rc=0 ps=9000d6c50 words vs=512 ps=312
gna00 pipeline rc=0 pipe=9000d6e00 layout=NULL nodesc noattrib novs no-blend no-depth
gna00 gpu_ready=1 raster_ready=1 nimg=2
gnm00 gnm=42 psub=8004811b0 pdone=800481720 src=208200000 ib=208400000
gna00 tex img rc=0 img=900126cb0 linear 256x256 sampled+dst
gna00 tex memreq sz=262144 align=256 bits=2d mt=2
gna00 tex mem rc=0 mem=9000d8940 map=43fe840000 mt=2
gna00 tex bind rc=0 off=1835008 rowpitch=1024 va=43fea00000
gna00 sampler rc=0 smp=9000d8ad0 dsl rc=0 dsl=9000d8b60 nearest clamp
gna00 pl rc=0 pl=9000d79f0 pool rc=0 pool=9001272b0 sets rc=0 set=900127368
gna00 texbuf rc=0 buf=9000d8d60 bind rc=0 off=1835008
gna00 texssbo rc=0 buf=9000d8d60 desc_written=1
radv/ps4: submit 3: 3 IBs (first 200092060, 32 bytes) = 0, GPU completed 2, 0 memory writes checked, 0 disabled
gna00 tex barrier alloc=0 end_rc=0 submit_rc=0
gnm00 tex_dma rc=0 done_rc=0 op=0x11 size_dw=65536 dst=43fea00000 src=208200000
gna00 tex DMA ACCEPTED - checkerboard now resident at tex VA
gna00 tex vs rc=0 vs=9000dcf00 ps rc=0 ps=9000dd180 V51MODULES vs=512 ps=312
gna00 texpipe rc=0 texpipe=900128d60 RUNGC-SSBO quad6
gna00 tex_ready=1 raster_ready=1 nimg=2
step vsync_raster flip=-1 fliprate=-1 (default vsync)
radv/ps4: submit 4: 3 IBs (first 200092080, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
gna00 TEX first quad end_rc=0 submit_rc=0 n=0 dma_rc=0
[wsi] flip 2 of buffer 1 (GPU-side)slowflip n=1 wait_ms=231
[wsi] flip 3 of buffer 0 (GPU-side)slowflip n=2 wait_ms=235
radv/ps4: submit 7: 3 IBs (first 2000920e0, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 4 of buffer 1 (GPU-side)slowflip n=3 wait_ms=239
[wsi] flip 5 of buffer 0 (GPU-side)slowflip n=4 wait_ms=234
radv/ps4: submit 10: 3 IBs (first 200092140, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 6 of buffer 1 (GPU-side)slowflip n=5 wait_ms=238
[wsi] flip 7 of buffer 0 (GPU-side)slowflip n=6 wait_ms=237
radv/ps4: submit 13: 3 IBs (first 2000921a0, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 8 of buffer 1 (GPU-side)slowflip n=7 wait_ms=236
[wsi] flip 9 of buffer 0 (GPU-side)slowflip n=8 wait_ms=238
radv/ps4: submit 16: 3 IBs (first 200092200, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 10 of buffer 1 (GPU-side)slowflip n=9 wait_ms=234
[wsi] flip 11 of buffer 0 (GPU-side)slowflip n=10 wait_ms=235
radv/ps4: submit 19: 3 IBs (first 200092260, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 12 of buffer 1 (GPU-side)slowflip n=11 wait_ms=233
[wsi] flip 13 of buffer 0 (GPU-side)slowflip n=12 wait_ms=236
radv/ps4: submit 22: 3 IBs (first 2000922c0, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 14 of buffer 1 (GPU-side)slowflip n=13 wait_ms=236
[wsi] flip 15 of buffer 0 (GPU-side)slowflip n=14 wait_ms=235
radv/ps4: submit 25: 3 IBs (first 200092320, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
[wsi] flip 16 of buffer 1 (GPU-side)slowflip n=15 wait_ms=233
[wsi] flip 17 of buffer 0 (GPU-side)slowflip n=16 wait_ms=233
radv/ps4: submit 28: 3 IBs (first 200092380, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
radv/ps4: GPU hang? waiting for 5, completed 3, submitted 28 - writing /data/Crema/gpu/gpu-hang.txt```

### VERBATIM RECEIPT — FINAL rung-(c) flight (v26e; RETR x3 = ffb4e3a44ac918c816a2af46f022f6b9)
```
MKW-BOOT1v26 build=01.52 title=MKWV00052 boot-texture
stage=exec pid=97
capture alt=0 modlist=0 reg=0 stopcpu=0
sysmod service=0 user=0 videoout=0 audio=0 pad=0
stage=heap
modwrap GnmDriver not_resident got=33
gnm_load rc=2a h=42 valid=800480690
directmem_size=536870912
directmem_alloc=128 rc=0 base=200200000
stage=gamefn a_in=deadbeef12345678
gamefn f_7003bb17f0 x0=788 x8=788 want=788 match=1
stage=vk_icd_pfn pfn=0 wsi=41e640
icd entries ci=1317a50 enum=1318290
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
vk_physdevs n=1
gnminfo ok dev=AMD Liverpool (PS4) (RADV BONAIRE) vendor=1002 id=9920
queue fam=0 n=1 flags=f
radv/ps4: bo 2 mapped GPU read-only at 43fffc8000
radv/ps4: bo 3 mapped GPU read-only at 44fffec000
radv/ps4: bo 4 mapped GPU read-only at 43fffa4000
vk_device rc=0 dev=90005bac0
surface rc=0 surf=900071fe0
caps rc=0 1920x1080 min=2 max=3
[wsi] videoout stubs bound (open=80046aad0 flip=80046b8a0 hide=8007d8f30)[wsi] vo_open rc=4e110100 handle=1309737216[wsi] img 0 va=43ff600000 pitch 1920 memtype 3[wsi] img 1 va=43fec00000 pitch 1920 memtype 3[wsi] swapchain of 2 images 1920x1080 pitch 1920, buffers 0+, flip 1swapchain rc=0 sc=900070300
swapchain_images n=2
radv/ps4: submit 1: 3 IBs (first 200092020, 32 bytes) = 0, GPU completed 0, 0 memory writes checked, 0 disabled
cmd rc=0 submit rc=0
acquire rc=0 idx=0
[wsi] flip 1 of buffer 0 (GPU-side)present rc=0 flips=1 videoout ok
loop win0=43ff600000 pitch=1920 sz=8294400
resstat rc=0 1920x1080 pane 1920x1080 refresh=3 flags=0
gna00 renderpass rc=0 rp=9001278a0 linear->present DONT_CARE/STORE
gna00 img=0 view rc=0 9000cac10 fb rc=0 9000ddab0 cb rc=0 9000cae90
gna00 img=1 view rc=0 9000d0a10 fb rc=0 9001276d0 cb rc=0 9000d0c90
gna00 vs rc=0 vs=9000d69d0 ps rc=0 ps=9000d6c50 words vs=512 ps=312
gna00 pipeline rc=0 pipe=9000d6e00 layout=NULL nodesc noattrib novs no-blend no-depth
gna00 gpu_ready=1 raster_ready=1 nimg=2
gnm00 gnm=42 psub=8004811b0 pdone=800481720 src=208200000 ib=208400000
gna00 tex img rc=0 img=900126cb0 linear 256x256 sampled+dst
gna00 tex memreq sz=262144 align=256 bits=2d mt=2
gna00 tex mem rc=0 mem=9000d8940 map=43fe840000 mt=2
gna00 tex bind rc=0 off=1835008 rowpitch=1024 va=43fea00000
gna00 sampler rc=0 smp=9000d8ad0 dsl rc=0 dsl=9000d8b60 nearest clamp
gna00 pl rc=0 pl=9000d79f0 pool rc=0 pool=9001272b0 sets rc=0 set=900127368
gna00 texbuf rc=0 buf=9000d8d60 bind rc=0 off=1835008
gna00 texssbo rc=0 buf=9000d8d60 desc_written=1
radv/ps4: submit 3: 3 IBs (first 200092060, 32 bytes) = 0, GPU completed 2, 0 memory writes checked, 0 disabled
gna00 tex barrier alloc=0 end_rc=0 submit_rc=0
gnm00 tex_dma rc=0 done_rc=0 op=0x11 size_dw=65536 dst=43fea00000 src=208200000
gna00 tex DMA ACCEPTED - checkerboard now resident at tex VA
gna00 tex vs rc=0 vs=9000dcf00 ps rc=0 ps=900128d60 V51VS+SSBOPS vs=512 ps=1012
FAULT sig=11 code=1 addr=40
FAULT rip=1395643 rsp=7eeff70c0
RET 0 = 1010101
RET 1 = 1010101
RET 2 = 1010001
RET 3 = 1322630
RET 4 = 1396180
RET 5 = 18bc839
RET 6 = 134d8c8
RET 7 = 7060504
RET 8 = 1cdc0de
RET 9 = 1248bee
RET10 = 62321f
RET11 = 18bc9f9
RET12 = 12b9042
RET13 = 126d6cb
RET14 = 126bedb
RET15 = 1269504
RET16 = 1887a23
RET17 = 14e1332
RET18 = 14e68c2
RET19 = 1edf805
RET20 = 126eb82
RET21 = 126e948
RET22 = 1246881
RET23 = 126e291
END(fault)```
