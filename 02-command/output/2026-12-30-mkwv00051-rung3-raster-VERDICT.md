# 2026-12-30 — MKWV00051 'BOOT1-RASTER' — RUNG 3: first shader-drawn primitive — PASS

## Verdict
**GPU RASTERIZATION PROVEN (submit+complete level).** vkCmdDraw inside the mesa(radv/ps4)→GNM
renderpass submitted and GPU-completed clean for 1239 consecutive raster frames, zero faults,
zero slowflips, sustained 39 Hz for 62 s alongside 1240 CPU-written frames. No fault-ladder
attempts were needed (attempts 0/2 used).

## Key handles (gna00 allocs, all rc=0)
- vs module = 9000d69d0 (SPIR-V 128 words), ps module = 9000d6c50 (78 words)
- graphics pipeline = 9000d6e00 — layout NULL, no descriptors, no vertex attributes,
  no blend, no depth-stencil (pDepthStencilState=NULL), static viewport+scissor 1920x1080
- renderpass = 9001278a0 (linear->present, DONT_CARE load / STORE)
- per-swap-image: img0 view=9000cac10 fb=9000ddab0 cb=9000cae90; img1 view=9000d0a10 fb=9001276d0 cb=9000d0c90
- FIRST vkCmdDraw frame: end_rc=0 submit_rc=0 n=1
- submits: 3 IBs each (first 32-byte IB), all "= 0, GPU completed" (EOP done), monotonic.

## Mechanics that worked (reusable substrate)
1. mesa vk backend (wsi fork libvulkan_radeon, same archive family as v50) accepts **hand-built
   SPIR-V 1.0 via vkCreateShaderModule** — no spirv compiler needed. VS emits fixed gl_Position
   from gl_VertexIndex (x=1-idx, y=2*(idx>>1)-1), PS returns constant MAGENTA (1,0,1,1).
2. **vkCreateGraphicsPipelines with pipelineLayout=NULL** works on this backend when there are no
   descriptors and no vertex attributes — no VkPipelineLayout/VkDescriptorSetLayout needed at all.
3. Draw path: BeginRenderPass(rp, fb[idx]) → vkCmdBindPipeline(GRAPHICS, pipe) →
   vkCmdDraw(3,1,0,0) → EndRenderPass → EndCommandBuffer → vkQueueSubmit(NULL fence) →
   vkQueuePresentKHR. CB per swap image, vkResetCommandBuffer(0) + reuse each frame.
4. Weak-ref member trap did NOT fire: radv pipeline/shader/draw members (radv_pipeline_init etc.)
   already resolved via the v15 member-force recipe + glue trampolines. No new members forced for v25.
5. Header trap: this Vulkan-Headers version has no `depthClamp` field in
   VkPipelineRasterizationStateCreateInfo — omit it.
6. Same-vs-proven flip discipline: single step, default vsync (flipParam untouched, NEVER IMMEDIATE),
   raster on frames&1==1, CPU vertical bars on even frames, 62 s cap, 39 Hz.

## Receipt (RETR x3 byte-identical, sha256 ebff844b8a3a885e86b57cdbd0e1c95afdff4a32c0459b7a4ca1a10662bac349, 97533 B)
App-lines verbatim (wsi flip-spam elided); full file: 2026-12-30-mkw_boot51-retr-verbatim.txt

```
MKW-BOOT1v25 build=01.51 title=MKWV00051 boot-raster
stage=exec pid=126
...
gna00 renderpass rc=0 rp=9001278a0 linear->present DONT_CARE/STORE
gna00 img=0 view rc=0 9000cac10 fb rc=0 9000ddab0 cb rc=0 9000cae90
gna00 img=1 view rc=0 9000d0a10 fb rc=0 9001276d0 cb rc=0 9000d0c90
gna00 vs rc=0 vs=9000d69d0 ps rc=0 ps=9000d6c50 words vs=512 ps=312
gna00 pipeline rc=0 pipe=9000d6e00 layout=NULL nodesc noattrib novs no-blend no-depth
gna00 gpu_ready=1 raster_ready=1 nimg=2
step vsync_raster flip=-1 fliprate=-1 (default vsync)
radv/ps4: submit 4: 3 IBs (first 200092080, 32 bytes) = 0, GPU completed 3, 0 memory writes checked, 0 disabled
gna00 FIRST vkCmdDraw frame end_rc=0 submit_rc=0 n=1
loop n=500 hz=40 flipArg=501 slow=0 raster=250 cpu=250
loop n=1000 hz=39 flipArg=1001 slow=0 raster=500 cpu=500
loop n=1500 hz=39 flipArg=1501 slow=0 raster=750 cpu=750
loop n=2000 hz=39 flipArg=2001 slow=0 raster=1000 cpu=1000
loop done n=2479 dur_ms=62043 last_present_rc=0 slow=0 raster=1239 cpu=1240
END
```

## Artifacts
- ATLAS ~/sandbox-0107: mkw_boot_tail_v25.c, v25gen.py (generator, hermetic copy of v24 chain),
  join_boot1_v25.py, link_boot25.sh, sign25.sh, mk_stage_v25.py, pkg25.sh,
  mkw_boot1_v25.elf, eboot_boot25.bin, stage-boot1v25/IV0000-MKWV00051_00-MKWVBOOT10000051.pkg
  (58,851,328 B, sha256 2c188a1e64b94fec68abc2d91925f7b10e28a09c072039532ba3665085ec1af0 push-verified by pull-back)
- Console: /data/MKWPROBE/mkw_boot51.txt; titles MKWV00048/49/50/51 all installed (nothing uninstalled).

## Console state after flight
MKWV00051 launched via ps4ctl (kill-first killed MKWV00050), ran 62 s loop, parked in END usleep.
Left parked — no relaunch, no restart. Install/launch were zero-keypress MCP lane.

## TV-ask
Operator: confirm on screen — magenta triangle (full-screen big triangle) alternating with CPU
vertical color bars, ~2 alternations per vsync frame pair at 39 Hz.
