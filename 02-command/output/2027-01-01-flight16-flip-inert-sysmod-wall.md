---
worm-record: command-output
date: 2027-01-01
lane: mkw-boot
flight: 16
tid: MKWV00070
---

# Flight 16 — v46 flip-shape submit-1 (sealed: atlas:~/mkw-ps4/verdict-f16.md)

Flip shape shipped correctly (gate 69/0, parity PASS) but NEVER FIRED on console — its own
guard was right: probe init prints `sysmod service=0 user=0 videoout=0 audio=0 pad=0` and
`[wsi] vo_open rc=4e110100` (VideoOut open FAILED) -> flip-capable entry unbound -> emitted
bytes byte-identical to v45; prepareFlip markers verified ABSENT in ibFULL-1.bin.

RE-ROOTED WALL: divergence vs SMW positive control is the probe's SERVICE/MODULE provisioning
(debug-signed pkg: only libsyscmdprx; sysmodule loads all fail). A Gnm context with no
SystemService/UserService/VideoOut = zeroed kernel SET_BASE preamble (payload 0/0x0) ->
Bad packet Reserved bit 0xc0001700 (identical to f15; flip hypothesis NEUTRAL, not falsified).

Next: flight-16b PKG-side zero-fork-variable — proper module/service bring-up; reference =
SMW boot-trace pulled at ~/mkw-ps4/f16-re/smwlive-20270101/. v46 flip guard fires on its own
once vo_open succeeds. Correlate: WROTE_THEN_CRASHED + CRASH_gpu_bad_packet_submit1_0xc0001700
( classifier fix live). Artifacts: ~/mkw-flight16-20270101/{harvest,obs-f16.json}; v46 shas
in ~/mkw-ps4/SHAS-v46-staged.txt.
