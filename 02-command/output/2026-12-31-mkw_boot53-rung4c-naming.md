# MKW boot53 RUNG-4c — NAMING FLIGHT (trace-3 checkpoint extraction)

Date: 2026-12-31 (ATLAS local ~00:54)
Lane: MKW PS4 boot-lane, console PS4 9.60 GoldHEN @ 192.168.1.177
Scope: install pre-built trace-3 pkg (stage-boot1v27) + extract checkpoint sequence. No source edits, no rebuilds.

## Flight record
- Staged pkg verified pre-flight: `sha256 7e4c7660843767b74bdf626d42b5ed49caabec9e284cdf585d4c1289ab0f70a1` (matches rung-4b staged hash).
- Install (`flight53.sh a`): BGFT task 000000df tx 58982400/58982400, `AppInstallApp(...)=0x00000000`; list_apps confirms MKWV00053 present.
- Kill-first + launch (`flight53.sh b`): KillApp accepted; `LaunchApp(off) rv=0x60001F0C appId=0x60001F0C`, LncUtilSetAppFocus rv=0x00000000; AppFocusChanged [NPXS20001] -> [MKWV00053]; eboot.bin opened. Receipt line `MKW-BOOT1v27 build=01.53 title=MKWV00053 boot-ssbo-forkfix` confirms NEW build executed.
- Launch attempts used: 1 of 2 budget.
- Console logged: `App Crash PID=0x70 reason=0xb` → `All processes exited` → `AppFocusChanged [MKWV00053] -> [NPXS20001]`.

## Receipt retrieval (console FTP :2121 → /data/MKWPROBE/mkw_boot53.txt)
RETR x3 via curl, byte-identical (5212 bytes):
```
df459bd05c12a3e710b7e36c86f47f9b55c1323e2714e2772849d8a838665959  /tmp/retr_1.bin
df459bd05c12a3e710b7e36c86f47f9b55c1323e2714e2772849d8a838665959  /tmp/retr_2.bin
df459bd05c12a3e710b7e36c86f47f9b55c1323e2714e2772849d8a838665959  /tmp/retr_3.bin
```
ATLAS copies kept: /tmp/retr_{1,2,3}.bin; latest /tmp/r53_*.txt /tmp/s53_*.txt untouched by this flight (flight53 leg-a/b logs stream separately).

## Verbatim PS4_TRACE checkpoint sequence (trace+fault region)
Pipeline #1 (sets=0):
```
4bGPC-0 import_info enter
4bGPC-1 import_info done
4bGPC-2 genstate enter
4bSTAGEINIT stage=1
4bSTAGEINIT done sets=0
4bSTAGEINIT stage=16
4bSTAGEINIT done sets=0
4bGPC-3 genstate done rc=0
4bGPC-4 compile call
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
```
(... pipeline #1 completes: `gna00 pipeline rc=0`, submit `GPU completed 0`, present rc=0; pipeline #2 identical checkpoint block with sets=0, then `gna00 pipeline rc=0 pipe=90013a340 ...`, submit `GPU completed 2`, checkerboard tex DMA ACCEPTED.)

Pipeline #3 (V51VS+SSBOPS shader pair, vs=512 ps=1012 — first with sets>=1):
```
4bGPC-0 import_info enter
4bGPC-1 import_info done
4bGPC-2 genstate enter
4bSTAGEINIT stage=1
4bSTAGEINIT done sets=1
4bSTAGEINIT stage=16
4bSTAGEINIT done sets=1
4bGPC-3 genstate done rc=0
4bGPC-4 compile call
mesa: shader cache: 0 found, 3 not (?)
FAULT sig=11 code=1 addr=40
FAULT rip=13960a3 rsp=7eeff70c0
RET 0 = 1010101
RET 1 = 1010101
RET 2 = 1010001
RET 3 = 1322c10
RET 4 = 1396be0
RET 5 = 18c4089
RET 6 = 134df38
RET 7 = 7060504
RET 8 = 1cdc0de
RET 9 = 1248e0e
RET10 = 62321f
RET11 = 18c4249
RET12 = 12b9382
RET13 = 126da0b
RET14 = 126c1dc
RET15 = 1269794
RET16 = 188c073
RET17 = 14e19e2
RET18 = 14e6f72
RET19 = 1ef2bfa
RET20 = 126eec2
RET21 = 126ec88
RET22 = 1246aa1
RET23 = 126e5d1
END(fault)
```
`repack ENTER` checkpoint: NEVER fired in any pipeline (consistent with rung-4b repack attribution disproof).

## NAMED CRASHING CALL
LAST checkpoint before FAULT = `4bGPC-4 compile call`.
The crashing call is the **GPC-4 compile call — the per-pipeline compile dispatch taken by radv_graphics_pipeline_init after `genstate done rc=0`** (radv_pipeline_compile). Inside that call the crash lands AFTER the pipeline-cache line `mesa: shader cache: 0 found, 3 not (?)` and BEFORE `4bFILLNGG` (radv_fill_shader_info_ngg never entered for pipeline #3).
Suspects CLEARED by this flight for the crashing pipeline: radv_graphics_pipeline_import_graphics_info (GPC-1 done), radv_generate_graphics_pipeline_state (GPC-3 rc=0), radv_pipeline_stage_init (both stages done with sets=1), and the layout/sets dereference path (sets=1 printed clean). Crash window narrowed from rung-4b's six-call list to the interior of the GPC-4 compile call, between shader-cache lookup and radv_fill_shader_info_ngg — descriptor (sets>=1) pipeline only; sets=0 pipelines passed end-to-end rc=0.
Fault signature unchanged: SIG11 code=1 addr=0x40, wild-jump rip=13960a3 (same repack-region landing family as 4b).

## Console end state (verified by read)
- App died in-flight (reason=0xb); no kill required.
- FTP foreground oracle: `/mnt/sandbox/` list → NO_MKWV_SANDBOX_DIR (no MKWV app running).
- Focus: `[SL] AppFocusChanged [MKWV00053] -> [NPXS20001]` — console at menu. Tiles 44-53 intact; MKWV00053 = trace-3 build.

## Artifacts
- Console: /data/MKWPROBE/mkw_boot53.txt (5212 B, sha df459bd0…)
- ATLAS: /tmp/retr_1.bin /tmp/retr_2.bin /tmp/retr_3.bin (byte-identical), ~/sandbox-0107/stage-boot1v27 pkg sha 7e4c7660… (installed), ~/sandbox-0107/{retr53,focus53,precheck53}.sh
