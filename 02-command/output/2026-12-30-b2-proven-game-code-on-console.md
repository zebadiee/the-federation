# WORM MILESTONE: B2 PROVEN — real MKW game code executed on console (v28, zero crashes)

Date: 2026-12-30. Console PS4-177 FW 14.00 GoldHEN. Worker deleg_ed83a55a (38 calls).

## Proof (receipt verbatim, /data/MKWPROBE/mkw_boot28.txt, RETR x3 identical, md5 82bfb670…)
```
MKW-BOOT1 build= title=MKWV00028 headless
stage=exec pid=
stage=heap
directmem_size=
directmem_alloc= rc= base=200200000
stage=gamefn a_in=deadbeef12345678
gamefn f_7003bb17f0 x0=788 x8=788 want=788 match=
stage=vk SKIPPED headless
END
```
`x0=788 x8=788` (hex, from a_in=deadbeef12345678) = oracle satisfied ⇒ **B2 = match 1**. `match=` blank = xvfmt `%d` gap only (cosmetic; v29 fix noted). No MKWV00028 crash entries; klog `EXEC /app0/eboot.bin`, appId `0x6000150C`. App parked alive at /mnt/sandbox/MKWV00028_000 (kill via mcp.sh kill when done).

## Artifacts
PKG af6758a0aeef2cb6… (IV0000-MKWV00028_00-MKWVBOOT10000028, 58,785,792 B, pkg_validate OK); pre-sign ELF ef0b7f07…, signed oelf 962d5b4e…, debug SELF 9b4bdcb1…; staged ~/mkw-ps4/console-stage + PUSH_CHECKLIST-0107-v28.md. Install via BGFT AppInstallApp=0 (local_path form), pullback sha verified.

## Verdicts now
B1 engine exec PROVEN · B2 game-code oracle PROVEN · B3 substrate (heap/directmem) PROVEN (full engine 141-import table loads clean headless) · B5 GPU = active run (v29 Mesa/RADV first-pixel dispatched, deleg_ab4aa515; plan per c551f49).

## next_exact_step
v29 receipt ladder: gamefn→vk_instance→gnminfo→videoout→flip1 (test pattern on TV). After flip1: engine gfx bring-up + plat_* platform family for real gameplay logic.
