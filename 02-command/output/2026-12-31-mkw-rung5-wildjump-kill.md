# RUNG-5 — WILD JUMP KILLED (compile path) — GPU HANG IS THE NEXT GATE

Date: 2026-12-31 (fleet: PS4-177 GoldHEN 9.60, wsinop fork mesa 26.0.8, r4b fat .a unchanged)
Flights used: 2/2 (build 01.54 = v28 fixed module; build 01.55 = v29 diagnostic constant-index).
Console ended menu-parked (kill accepted x3, klog idle 4 s, no restart, no flipParam).

## 1. Symbolized call path (final truth)

The “wild jump rip=13960a3 inside ac_nir_repack + RET chain” was an ARTIFACT of the app’s own
crash handler: it reads ucontext at `uc+0x40`, labels slot regs[20] “rip” and regs[23] “rsp”, and
scans memory from regs[23]. On this platform those slots are not RIP/RSP (values printed as RET
were data words, not return addresses; every “frame” lands mid-function, impossible for real
returns). v28 adds a UCW00..24 register-window dump to settle calibration on any future fault.

The REAL fault (static proof from the linked ELF mkw_boot1_v27.elf, symtab+link.x base):

    radv_shader_spirv_to_nir = 0xf95e60            (nm: T)
      f96091: e8 5a 06 0a 00   callq 0x10366f0 <spirv_to_nir>
      f96096: 48 83 c4 10      addq $0x10,%rsp
      f9609a: 49 89 c6         movq %rax,%r14       ; nir = NULL (vtn rejected the module)
      f960a3: 41 08 46 40      orb  %al,0x40(%r14)  ; <<< fault: write to [NULL+0x40]

Source: r4b-build/src/mesa/src/amd/vulkan/radv_shader.c:523-525 —

      nir = spirv_to_nir(spirv, ...);
      nir->info.internal |= is_internal;           // NO NULL CHECK (line 525)

matches the observed `FAULT sig=11 code=1 addr=40` exactly (SEGV_MAPERR write at 0x40).
Coincidence that fed the red herring: the value printed as “rip” (0x13960a3) symbolizes to
ac_nir_repack_invocations_in_workgroup+0x7d3 (a register value at fault time, R10-class), and the
RET scan from regs[23] picked up stale stack/struct words:
  1322c10 -> aco::SchedILP add_entry+0xed0 (mid-function)
  1396be0 -> ac_nir_op_supports_packed_math_16bit+0x20 (prologue, mid-function)
  1248e0e -> aco select_vs_prolog+0x147e (mid-function)
  134df38 -> aco validate_ir+0x1018 (mid-function)
  7060504 -> KDB bss region;  1cdc0de -> main_fn_addrs rodata — i.e. DATA, not code returns.

Call path (static, fork source): radv_cmd_draw -> … -> radv_graphics_pipeline_create ->
radv_pipeline_compile(=radv_graphics_shaders_compile) -> radv_shader_spirv_to_nir (radv_shader.c)
-> spirv_to_nir (vtn) -> vtn_setjmp/longjmp clean fail -> returns NULL -> fault at line 525.

## 2. ROOT CAUSE (evidence class: malformed hand-written SPIR-V in the app; NOT weak symbols)

ps3_spv (pipeline #3 SSBO PS, hand-written in mkw_boot_tail_v27.c) has 4 encoding defects:

  D1 word 135: duplicated OpLabel header — stream `0x000200f8 0x000200f8 0x00000018`:
     label id read as 0x200f8 (> idbound 0x31), next word `0x00000018` parsed as wc=0 header →
     instruction stream desync. Host repro with the fork's own vtn:
     "SPIR-V parsing FAILED … SPIR-V id 11 is the wrong kind of value … 248 bytes into the binary".
  D2 words 120/123/126: OpVariable wc=3 missing the StorageClass operand
     (ids 0x13 fragcoord, 0x14 color-out, 0x15 SSBO).
  D3 word 62: OpTypeArray length operand references OpConstant id 0xb defined 26 words later
     (word 88); fork vtn resolves the length at declaration → rejects forward-ref.
  D4 body ISub(0x1f,0xc): idx = (x&255)+(y&255)-256 → NEGATIVE for x+y<256 → OOB SSBO read
     (would GPUDUMP the first draw even if parse succeeded).

Corrections to rung-4 hypotheses (both refuted, evidence on record):
  - COS weak-symbol/member-force: mkw_boot1_v27.elf has **zero weak-undefined symbols**
    (nm -u: 7858 undefined, weak count 0). No archive-member force changes required; r4b
    libvulkan_radeon_wsinop27.a untouched, still proven.
  - rung-4c “decorations use shifted enums”: WRONG — fork spirv.h has BuiltIn=11, ArrayStride=6,
    Location=30, Binding=33, DescriptorSet=34, Offset=35; the app's 0xb/0x6/0x1e/0x21/0x22/0x23
    values were CORRECT all along.
  - vs1_spv == vs_spv byte-identical (working v51 VS); only ps3_spv was broken.

Fixer: ~/sandbox-0107 r5_fixps3.py regenerates the module (253→255 words): +3 StorageClass
words (Input/Output/Uniform), −1 dup label word, constants hoisted before OpTypeArray, ISub
operands swapped to 256−(y&255) (idx ∈ [1,511], in-bounds scrolling pattern preserved).
Host validation with fork's exact spirv2nir: original → parse FAILED; fixed → clean NIR
(num_ssbos:1, `deref_array &(*%15)[%10] (ssbo uint[65536])`).

## 3. Exact fix diff (files)

  mkw_boot_tail_v28.c: ps3_spv array replaced wholesale (generator r5_fixps3.py, output
    /tmp/ps3_fixed.c; word-level changes above, verifiable via r5_fixps3.py diff sections);
    fault handler + `UCW%02d` 25-slot register-window dump; build id 01.53 -> 01.54.
  mkw_boot_tail_v29.c (diagnostic): one dword in ps3_spv AccessChain: last operand 0x21 -> 0x0e
    (constant index 0); build id 01.55.
  No fork source changes (radv_shader.c NULL-check hardening NOT patched — deliberate: keep
    flight delta minimal; noted as safe upstream-style guard `if (!nir) return NULL;` after :524).

ELF fingerprints verified pre-flight: fixed-vars blob @0x1aa4dd0, dedup-label @0x1aa4e14,
ISub-swap @0x1aa4e9c in v28 ELF; const-idx AccessChain @0x1aa4ec4 in v29 ELF.

## 4. Receipts (verbatim, FTP /data/MKWPROBE/mkw_boot53.txt, RETR x3 byte-identical each flight)

FLIGHT-1 (build 01.54) sha256 98db24909c05f17a87f7abf27aa010dd17476079d33bfa510b0b9d1767dda072 (7283 B x3):
  … gna00 tex vs rc=0 vs=90013fee0 ps rc=0 ps=90013cdb0 V51VS+SSBOPS vs=512 ps=1020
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
  4bFILLNGG use_ngg=0            <<< FIRST TIME for sets=1 pipeline (was faulting here before)
  4bNGGGATE stage=0 is_ngg=0 cull=0
  4bPRELAY stage=0 sets=1 … 4bPOSTIO stage=0
  4bNGGGATE stage=4 is_ngg=0 cull=0
  4bPRELAY stage=4 sets=1 … 4bPOSTIO stage=4
  gna00 texpipe rc=0 texpipe=90013d230 RUNGC_SSBO tri3   <<< pipeline #3 rc=0 (was SIG11 before)
  gna00 tex_ready=1 raster_ready=1 nimg=2
  radv/ps4: submit 4: 3 IBs (first 200092080, 32 bytes) = 0, GPU completed 3, …
  gna00 TEXSSBO first quad end_rc=0 submit_rc=0 n=0
  [wsi] flip 2 … flip 17 (slowflip wait_ms ~235)
  radv/ps4: submit 25 … GPU completed 3 …
  radv/ps4: submit 28: 3 IBs (first 200092380, 32 bytes) = 0, GPU completed 3, …
  radv/ps4: GPU hang? waiting for 5, completed 3, submitted 28 - writing /data/Crema/gpu/gpu-hang.txt
  (no FAULT / no UCW / no END(fault) anywhere — wild jump DEAD)

FLIGHT-2 (build 01.55, constant-index SSBO) sha256 16458c06cd33bfa8dcb139590ee1e2b061ed9faa084f54087f87798fc027cd68 (7283 B x3):
  identical pipeline #3 compile region (4bFILLNGG, texpipe rc=0), identical wedge:
  “submit 4 … GPU completed 3” static through submit 28 → same “GPU hang? waiting for 5,
  completed 3, submitted 28”. gpu-hang.txt not retrievable via FTP (0 B; fopen likely failed in
  app sandbox — /data/Crema not writable by app).

## 5. Verdict

  WILD JUMP: KILLED. Descriptor-set pipeline (#3, sets=1, SSBO) now COMPILES CLEAN on the wsinop
  fork: 4bFILLNGG entered, full GATE/LAY/IO stage sequence completes, vkCreateGraphicsPipelines
  rc=0. Root cause was malformed app-side SPIR-V (D1-D3), NOT weak symbols / missing members.
  (Note: the mesa fork's radv_shader.c:525 NULL-deref-on-failed-vtn is an aggravating factor —
  one line of hardening would turn any future malformed-SPIR-V into a clean VK_ERROR instead.)

  RUNG-5 END-TO-END: BLOCKED by the next gate (flight budget 2/2, flight-2 wedged identically):
  the GPU stops on the FIRST set-bound draw (vkCmdBindDescriptorSets + SSBO quad): ring event
  completed count frozen at 3 while CPU keeps submitting. Constant-index shader rules out
  shader arithmetic/OOB as the trigger → wedge is in the set-bind/draw plumbing itself (first
  ever on this fork+winsys). “>=500 frames, no GPU hang?” NOT met.

  TEXTURES: still blocked — every real-texture path needs a bound descriptor set; same gate.
  (Pipeline #2's layout=NULL no-descriptor trick only covers set-free draws.)

## 6. Next named step (offline-first, then 1 flight)

  1) OFFLINE: diff the CS bytes radv emits for a no-set draw (working) vs set-bound draw in the
     fork: radv_cmd_buffer_setup_graphics / push_cb (radv_nir_shader_info cb_descriptors) /
     radeon_set_buffer_cs + ac_ps4 winsys buffer_get_gpu_address for (a) SSBO bo, (b) descriptor
     set bo. Suspects on gfx7: CB_USERDATA push for SSBO VA, descriptor bo mapping in ps4 winsys,
     or an invalid IB written only on the set path.
  2) FLIGHT-3 bisect: pipeline #3 keeps layout+bind (set stays) but PS becomes store-only
     (fragcoord passthrough, no SSBO deref): hang persists → CS/state wedge; passes → GPU page
     fault on SSBO VA (winsys mapping). Either result names the fix site.
  3) Optional hardening while rebuilding the fork anyway: NULL guard after spirv_to_nir in
     radv_shader.c:525 (return NULL → caller fails vkCreateGraphicsPipelines cleanly).

## 7. Artifacts (ATLAS unless noted)

  ~/sandbox-0107: r5_fixps3.py, make_v28_tail.py, make_v29_tail.py, join_boot1_v28/29.py,
    link_boot28/29.sh, sign28/29.sh, mk_stage_v28/29.py, pkg28/29.sh, flight54a/b.py,
    flight55a/b.py, r5_fl1_install.sh, r5_fl1_launch.sh, r5_fl2_install.sh, r5_fl2_launch.sh,
    r5_park.py, r5_focuscheck.py; mkw_boot_tail_v28.c, mkw_boot_tail_v29.c,
    mkw_boot1_v28.elf (sha256 in /tmp/r5_link28.log), mkw_boot1_v29.elf;
    stage-boot1v28/….pkg sha256 0a35e462c3be2a29544adc8ecda60f85a7dabb914ff8f82adfb84590f1425144
    (installed, build 01.54), stage-boot1v28→v29 pkg (installed, build 01.55 CURRENT on console).
  /tmp: ps3_fixed.spv/.c (canonical fixed module, 255 words), ps3_ci.spv (const-idx variant),
    r5_ps3_err.txt (host repro of parse failure), r5_ps3fix_nir.txt / r5_ci_nir.txt (clean NIR).
  Host mesa build: ~/r5-hostbuild (spirv2nir @ src/compiler/spirv/spirv2nir) — reusable.
  Receipts: /tmp/retr_*.bin (flight-2); flight-1 shas recorded above.

  CONSOLE STATE: MKWV00053 build 01.55 installed & last run; app killed (kill accepted x3);
  menu-parked; GPU idle (klog 4 s silent); no console restart used.
