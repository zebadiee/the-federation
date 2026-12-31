# PHASE-2 RUNG 2 — v50 / MKWV00050 'BOOT1-GPUDRAW' (refresh probe + first GPU-side draw)

Date: 2026-12-30 (flight ~21:00Z). Console: PS4 9.60 GoldHEN 192.168.1.177. No console restart, nothing uninstalled. MKWV00048 + MKWV00049 remain installed; MKWV00050 reinstalled/re-execed in place (reinstall_effective=True). Kill-first honored before launch.

## RETR integrity
mkw_boot50.txt fetched 3x from ftp://192.168.1.177:2121/data/MKWPROBE/, byte-identical:
sha256 = 9dd1212decc5edc0d872365d6625ddf989facb50c62558508d9cbf8abbcb1705 (69614->96339 B final file)
Verbatim copy: 2026-12-30-mkw_boot50-retr-verbatim.txt (same dir).

## OBJ A — refresh-rate probe matrix (verbatim PROBE lines)
PROBE base_vsync_default flip=-1 fliprate=-1 dur_ms=15003 frames=599 hz=39 slow=0
PROBE p1_vsync_rate60 flip=1 fliprate=0 dur_ms=5004 frames=200 hz=39 slow=0
PROBE p2_vsync_rate30 flip=1 fliprate=1 dur_ms=5022 frames=150 hz=29 slow=0
PROBE p3_immediate_rate60 flip=0 fliprate=0 dur_ms=5245 frames=22 hz=4 slow=21
PROBE p4_hsync_rate60 flip=2 fliprate=0 dur_ms=5010 frames=342 hz=68 slow=1
PROBE final_vsync_rate60 flip=1 fliprate=0 dur_ms=26713 frames=1068 hz=39 slow=0

Findings:
- Mode list: no EnumAvOut/Cap/GUI exports exist in the module list (sysmod videoout=0; zero modesym hits). Single exposed mode via resstat: 1920x1080 pane 1920x1080 refresh=3 (60 Hz class). Probe therefore collapsed to flipParam x flipRate matrix on the one mode.
- vsync flipParam=1 flipRate=0 -> 39 Hz sustained (NOT the old 30 Hz: v49's 30 Hz was CPU-blit loop pacing, not the flip ceiling).
- flipRate=1 (half-rate) -> 29 Hz exactly as commanded.
- IMMEDIATE flipParam=0 -> collapse to 4 Hz, slow=21, waits ~235 ms/frame: the equeue flipArg accounting stalls in immediate mode (do not use flipParam=0 with this wsi wait logic).
- HSYNC flipParam=2 -> 68 Hz = highest reachable loop rate on this mode (flips not vsync-gated; panel still 60 Hz so some flips are overwritten; 1 slowflip).
- End state left at final_vsync_rate60 (vsync-gated, slow=0, hz=39) = stable.

## OBJ B — first GPU-side draw: LANDED
gna00 graph alloc lines (verbatim):
gna00 renderpass rc=0 rp=9001278a0 linear->present DONT_CARE/STORE
gna00 img=0 view rc=0 9000cac10
gna00 img=0 fb rc=0 9000ddab0
gna00 img=0 cb rc=0 9000cae90
gna00 img=1 view rc=0 9000d0a10
gna00 img=1 fb rc=0 9001276d0
gna00 img=1 cb rc=0 9000d0c90
gna00 gpu_ready=1 nimg=2

Path: one vkCmdClearColorImage-family fill recorded into per-buffer command buffers through the same radv/ps4 winsys + libGnaw submit the flip uses. Zero submit faults across 1190 GPU frames (no gpu-fail line in receipt).

Cadence (verbatim):
loop n=300 hz=39 flipArg=301 free_dmem=0 slow=0 gpu=150 cpu=150
loop n=600 hz=39 flipArg=601 free_dmem=0 slow=0 gpu=300 cpu=300
loop n=900 hz=38 flipArg=901 free_dmem=0 slow=0 gpu=450 cpu=450
loop n=1200 hz=35 flipArg=1201 free_dmem=0 slow=22 gpu=600 cpu=600
loop n=1500 hz=37 flipArg=1501 free_dmem=0 slow=22 gpu=750 cpu=750
loop n=1800 hz=37 flipArg=1801 free_dmem=0 slow=22 gpu=900 cpu=900
loop n=2100 hz=38 flipArg=2101 free_dmem=0 slow=22 gpu=1050 cpu=1050
loop done n=2381 dur_ms=62000 last_present_rc=0 slow=22 gpu=1190 cpu=1191
(slow=22 is entirely the p3_immediate probe window; slowflip n=950..957 wait_ms~235 + n=971.)

Raw GNM probe after loop (verbatim):
gnm00 gnm_handle=42
gnm00 submit=8004811b0 done=800481720
gnm00 dm alloc src rc=0 base=208200000 | ib rc=0 base=208400000
gnm00 raw_dma rc=0 done_rc=0 op=0x11 cnt=7 dst=43ff2978f0 src=208200000
gnm00 raw DMA ACCEPTED - buffer1 row900 x60: gradient block if opcode right
END
=> Transfer-engine DMA (op 0x11) submitted through raw sceGnmSubmit and GPU-completed (done_rc=0). GNM submit/done rings are live outside mesa.

## Link fix (root cause of the earlier CreateFramebuffer crash)
radv/vk_common entrypoints are weak refs; vk_common_CreateFramebuffer lives in vk_framebuffer.c.o which nothing strong-referenced -> dispatch slot NULL -> rip=0-class fault (fixed per RETR0=402fff inside f_7003a643a0 + nm weak analysis). Fix: extracted member ps4/vk_framebuffer.c.o and added explicitly to link_boot24.sh (same v15 member-forcing recipe). rc=0 after.

## Artifacts (ATLAS ~/sandbox-0107)
- mkw_boot_tail_v24.c (new; v23 originals untouched)
- v24gen.py, link_boot24.sh, sign24.sh, mk_stage_v24.py, pkg24.sh (hermetic v24 chain)
- ps4/vk_framebuffer.c.o (extracted member, forced into link)
- stage-boot1v24/, PKG IV0000-MKWV00050_00-MKWVBOOT10000050 (payload 39920 B, eboot sha256 4f313102...)
- Console: /data/MKWPROBE/mkw_boot50.txt (96339 B)

## Console state after flight
FTP :2121 responsive, v50 ran clean END (no app crash, no GPU fault, last_present_rc=0), visible end-state = vsync ~39 Hz alternating CPU/GPU pattern. v49 killed pre-launch; nothing uninstalled.

## Operator TV-ask
Screen should show CPU-drawn vertical bars on odd frames alternating with GPU-drawn horizontal gradient bars on even frames at ~39 Hz (visible as shimmer/alternation at half-rate). Additionally the final raw-GNM DMA paints a static gradient block in the bottom area (row 900, 60 rows tall) of buffer 1 if it was the last presented buffer. Operator confirmation of the alternating gradient = visual closure of OBJ B.

**CLOSED:** operator confirmed on-screen "multi stripes" ack 2026-12-30 21:1x — alternating CPU/GPU stripe pattern observed live. GPU-produced pixels visually verified on the PS4.

## Next named step
GPU path proven end-to-end (mesa clear + raw GNM DMA both GPU-completed). Next: replace clear-color fill with a shader-passage (GnmGraphicsCommandBuffer via mesa vkCmdDraw with tiny VS/PS producing a moving pattern) to prove GPU *rasterization* (not just clears/DMA), then wire that draw into the flip loop as the v51 rung.
