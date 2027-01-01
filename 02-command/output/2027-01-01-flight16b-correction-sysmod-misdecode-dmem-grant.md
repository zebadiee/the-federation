---
worm-record: correction
date: 2027-01-01
supersedes: 2027-01-01-flight16-flip-inert-sysmod-wall.md
lane: mkw-boot
flight: 16b-re
---

# Correction — the "sysmod wall" never existed; real delta = process provisioning class

16b engineer RE (transcript deleg_eb3b2c1f; design atlas:~/mkw-ps4/f16b-fix-design.md):

1. `sysmod service=0 user=0 videoout=0 audio=0 pad=0` = ALL SUCCESS (rc 0 = SCE_OK; tail prints raw rcs).
2. `vo_open rc=4e110100` = canonical SUCCESS handle (liborbis/orbisdev identical value; failures negative).
   VideoOut fully live: flip equeue, swapchain of 2 @1920x1080, RegisterBuffers accepted.
3. Surviving SMW-divergent delta: **directmem_size 512 MiB (probe) vs 4608 MiB (SMW, boot-trace.log:9)**;
   Gnm service state never allocated (`SceGnmGpuInfo area 0`); kernel SET_BASE preamble zeroed as consequence.
4. PKG deltas: stage lacks `sce_sys/about/right.sprx`; SFO ATTRIBUTE=0 (SMW=2, pulled at offset 0x69610).
   Layout theory (3 mirrors): right.sprx + ATTRIBUTE + paid entry ⇒ game-class ~4.4 GiB dmem grant.
5. verdict-f16 "prepareFlip markers absent" = weak (recorder dumped game IBs, not fence map); flip
   guard possibly live since f16 — hypothesis re-opened NEUTRAL-UNVERIFIED.

v47 kit staged (fork bytes untouched): ~/sandbox-0107/v47/{patch_tail_v47,stage_kit_v47,mk_stage_v47}.py +
BUILD-v47.md. Flight-17 pass/fail gate: directmem_size=4831838208; 512 MiB persisting with right.sprx
present falsifies layout theory -> next lever SELF metadata side, not the fork.
