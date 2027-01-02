# 2027-01-02 — Flight 21: FULL BUILD CONFIRMED FUNDED (4608 MiB, int64) — submit wall persists unchanged; starvation theory CLOSED; new wall = Gnm service provisioning

WORM entry. v50 (MKWV00076, pkg 316c9b210dbb17853379730010f804be21cf866823a6b023146828ecc38bd6e3, pinned from console RETR match) = v48 with ONE variable: int64 directmem reader (fork fat archives sha-equal to v48 sealed state; sign chain sign48-modulo-names; tail hunk = 4 lines, reverse-map byte-proven).

Ladder76 (verified via pf.Console FTP channel): directmem_size=4831838208 bytes = 4608 MiB; directmem_alloc=3072 rc=0 base=200200000 (3 GiB alloc succeeds); sysmod all rc=0; SceGnmGpuInfo area 0 PERSISTS; modwrap GnmDriver not_resident got=15/16; submit 1 GPU completed 0; klog Bad packet Reserved bit 0xc0001700 0 0 0x0 — identical wall to f15-f18.

Wall 16b-dmem-grant CLOSED: grant achieved (f19/f20 minimal 4608 + this full-build 4608) and does NOT gate the wall. New wall-class 'gnm-provisioning' opens with fresh attempt budget; ranked hypothesis 1: libSceGnmDriver module RESIDENCY (our modwrap path logs not_resident; games import it NEEDED so kernel loads at spawn). Verdict: atlas:~/mkw-ps4/verdict-f21.md. SMW-merge gate remains PAUSED_WALL_CLEARED (operator-only).
