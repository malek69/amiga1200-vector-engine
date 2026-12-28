#!/usr/bin/env python3
"""
build_flukes_640p.py - Buduje Fluke 1 i Fluke 2 w PRAWDZIWYM AGA 640x480
Non-Interlaced @ 50.02 Hz (4 bitplany / 16 kolorow 24-bit, stereo Paula DMA).
"""
import hashlib, os, shutil, struct, subprocess, sys, tempfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "archive", "tools"))
sys.path.insert(0, os.path.join(REPO, "tools"))

import build_fluke_demo as f1
import build_fluke2_demo as f2
from build_640p_demos import mk_ico, mk_lha, mk_zip, parse_hunks, OUT_DIR

EON_SRC = "/home/malek69/freespace2-thea1200/engine/eon_poly_player.i"
GFX_4BPL = os.path.join(REPO, "tools", "demo_640p_src", "gfx_640p_4bpl.i")

FLUKE_MAIN_ASM = """
        machine 68020
        section code,code

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program

        lea     fluke_pal16,a0
        bsr.w   load_fluke_pal16
        bsr.w   setup_paula_stereo
        clr.l   vbl_tick

mainloop:
        ; Wyczysc chunky_buf (640x480 = 307200 B = 19200 * 16 B)
        lea     chunky_buf,a0
        move.w  #(640*480/16)-1,d0
        moveq   #0,d1
        cnop    0,4
.cl_lp: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl_lp

        move.l  vbl_tick(pc),d0
        moveq   #0,d1
        move.w  fluke_frame_count,d1
        cmp.l   d1,d0
        blo.s   .f_ok
        moveq   #0,d0
        clr.l   vbl_tick
.f_ok:
        lea     fluke_frame_table,a1
        lsl.l   #2,d0
        move.l  (a1,d0.l),a2
        moveq   #0,d4
        moveq   #0,d5
        bsr.w   af_play_eon_scene

        bsr.w   c2p_640x480_4bpl
        move.b  #1,swap_ready
        bsr.w   wait_vbl

        ; Wyjscie: LMB, Fire joysticka lub ESC
        btst    #6,$bfe001
        beq.s   shutdown
        btst    #7,$bfe001
        beq.s   shutdown
        cmp.b   #$75,$bfec01
        bne.w   mainloop

shutdown:
        move.w  #$000f,$dff096
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

setup_paula_stereo:
        bset    #1,$bfe201
        bclr    #1,$bfe001
        lea     $dff000,a5
        move.w  #$0780,$09a(a5)
        move.w  #$000f,$096(a5)
        move.l  #pcm_left_start,$0a0(a5)
        move.l  #pcm_right_start,$0b0(a5)
        move.l  #pcm_right_start,$0c0(a5)
        move.l  #pcm_left_start,$0d0(a5)
        move.w  #(pcm_left_end-pcm_left_start)/2,d0
        move.w  d0,$0a4(a5)
        move.w  d0,$0b4(a5)
        move.w  d0,$0c4(a5)
        move.w  d0,$0d4(a5)
        move.w  #PAULA_PER,d0
        move.w  d0,$0a6(a5)
        move.w  d0,$0b6(a5)
        move.w  d0,$0c6(a5)
        move.w  d0,$0d6(a5)
        move.w  #48,d0
        move.w  d0,$0a8(a5)
        move.w  d0,$0b8(a5)
        move.w  d0,$0c8(a5)
        move.w  d0,$0d8(a5)
        move.w  #$820f,$096(a5)
        rts

        cnop    0,4
disp_bpl1: dc.l 0
disp_bpl2: dc.l 0
disp_bpl3: dc.l 0
disp_bpl4: dc.l 0
draw_bpl1: dc.l 0
draw_bpl2: dc.l 0
draw_bpl3: dc.l 0
draw_bpl4: dc.l 0

RECIP_TABLE_PLACEHOLDER

        include "gfx_640p_4bpl.i"
        section code,code
        include "eon_poly_player.i"
        section code,code
        include "fluke_data.i"

        section audio_chip,data_c
        cnop    0,4
pcm_left_start:
        incbin  "fluke_audio_l.raw"
pcm_left_end:
        cnop    0,4
pcm_right_start:
        incbin  "fluke_audio_r.raw"
pcm_right_end:

        section vec_fast,bss_p
        cnop    0,4
af_dyn_poly:    ds.w 128
chunky_buf:     ds.b 307200
        end
"""

SLAVE_FLUKE_TMPL = """        machine 68020
        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0036
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    $00200000
        dc.w    _n-ws,_c-ws,_i-ws,0
        dc.l    0
        dc.w    0,0
_n:     dc.b    "{TITLE}",0
_c:     dc.b    "malek69 & Gemini AI (2026)",0
_i:     dc.b    "TRUE AGA 640x480 Non-Interlaced @ 50.02 Hz",10,"4 bpl (16 colors 24-bit) | Stereo Paula DMA",10,"Press LMB / Fire / ESC to Exit",0
_e:     dc.b    "{EXE}",0
        even
rl:     dc.l    0
hb:     dcb.l   32,0
_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        ; Stub ExecBase + graphics.library
        lea     $1000.w,a6
        move.l  a6,4.w
        move.w  #$0003,296(a6)
        lea     s_rts(pc),a0
        move.w  #$4ef9,-132(a6)
        move.l  a0,-130(a6)
        move.w  #$4ef9,-138(a6)
        move.l  a0,-136(a6)
        move.w  #$4ef9,-414(a6)
        move.l  a0,-412(a6)
        move.w  #$4ef9,-552(a6)
        lea     s_opn(pc),a0
        move.l  a0,-550(a6)
        lea     $1400.w,a3
        lea     s_cop(pc),a0
        move.l  a0,38(a3)
        move.w  #$4ef9,-222(a3)
        lea     s_rts(pc),a0
        move.l  a0,-220(a3)
        move.w  #$4ef9,-456(a3)
        move.l  a0,-454(a3)
        move.w  #$4ef9,-462(a3)
        move.l  a0,-460(a3)
        move.w  #$4ef9,-228(a3)
        move.l  a0,-226(a3)
        move.w  #$4ef9,-888(a3)
        move.l  a0,-886(a3)
        move.w  #$4ef9,-270(a3)
        lea     s_tof(pc),a0
        move.l  a0,-268(a3)
        ; Hunki: H0=code(ExpMem), H1=chip_cop, H2=chip_bpl(307200B), H3=audio_chip, H4=vec_fast(ExpMem)
        lea     $00040000,a0
        move.l  #(327680/4)-1,d0
.cl_c:  clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .cl_c
        lea     ws(pc),a1
        move.l  $20(a1),d4
        lea     hb(pc),a3
        move.l  d4,(a3)+                ; H0: code
        move.l  #$00040000,(a3)+        ; H1: chip_cop
        move.l  #$00041000,(a3)+        ; H2: chip_bpl (307200 B)
        move.l  #$0008d000,(a3)+        ; H3: audio_chip
        move.l  d4,d0
        add.l   #{H4_ADDR},d0
        move.l  d0,(a3)+                ; H4: vec_fast
        ; Zaladuj H0, H1, H3
        move.l  #{H0_SZ},d0
        move.l  #{H0_OFF},d1
        lea     _e(pc),a0
        move.l  hb(pc),a1
        jsr     76(a2)
        move.l  #{H1_SZ},d0
        move.l  #{H1_OFF},d1
        lea     _e(pc),a0
        move.l  #$00040000,a1
        jsr     76(a2)
        move.l  #{H3_SZ},d0
        move.l  #{H3_OFF},d1
        lea     _e(pc),a0
        move.l  #$0008d000,a1
        jsr     76(a2)
        ; Relokuj H0
        move.l  #{R0_SZ},d0
        move.l  #{R0_OFF},d1
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #{REL_TMP},a1
        jsr     76(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #{REL_TMP},a0
        move.l  hb(pc),a1
        bsr.s   do_rel
        move.l  hb(pc),a0
        jsr     (a0)
        pea     0.w
        move.l  rl(pc),a0
        jmp     4(a0)
do_rel: lea     hb(pc),a3
.dr:    move.l  (a0)+,d7
        beq.s   .dn
        move.l  (a0)+,d0
        move.l  (a3,d0.w*4),d2
.rl:    move.l  (a0)+,d4
        add.l   d2,(a1,d4.l)
        subq.l  #1,d7
        bne.s   .rl
        bra.s   .dr
.dn:    rts
s_opn:  move.l  #$1400,d0
s_rts:  rts
s_tof:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   s_tof
        rts
s_cop:  dc.l    $01000200,$fffffffe
        end
"""

def init_recip_asm():
    vals = ["0"] + [str((1 << 16) // dy) for dy in range(1, 516)]
    lines = ["recip_table_32:"]
    for i in range(0, len(vals), 16):
        lines.append("    dc.l " + ",".join(vals[i:i+16]))
    return "\n".join(lines)

def build_fluke(exe_name, pkg_name, title, pal, frames, per, dur_sec, gen_audio_fn):
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"\n=== Budowanie {exe_name} (640x480p @ 50.02 Hz, 4 bpl / 16 kol.) ===", flush=True)
    hz_r = 3546895.0 / per
    with tempfile.TemporaryDirectory() as td:
        gen_audio_fn(os.path.join(td, "fluke_audio_l.raw"), os.path.join(td, "fluke_audio_r.raw"), hz=hz_r, duration_sec=dur_sec)
        shutil.copy2(GFX_4BPL, os.path.join(td, "gfx_640p_4bpl.i"))

        # Przygotuj czyste eon_poly_player.i dla PELNEGO 640x480 z szybkim recip_table_32
        raw_ep = open(EON_SRC).read().replace("af_dyn_poly(pc)", "af_dyn_poly")
        raw_ep = raw_ep.replace("mulu.w  #320,d7", "mulu.w  #640,d7")
        raw_ep = raw_ep.replace("lea     320(a0),a0", "lea     640(a0),a0")
        raw_ep = raw_ep.replace("cmp.w   #255,d1", "cmp.w   #479,d1")
        raw_ep = raw_ep.replace("cmp.w   #319,d3", "cmp.w   #639,d3")
        raw_ep = raw_ep.replace("cmp.w   #319,d5", "cmp.w   #639,d5")
        raw_ep = raw_ep.replace("move.w  #319,d5", "move.w  #639,d5")
        old_div = """        move.w  8(sp),d0                ; x2
        move.w  4(sp),d2                ; x1
        sub.w   d2,d0                   ; x2 - x1
        swap    d0
        clr.w   d0
        divs.l  d7,d0                   ; step_short_bot (d0.l)"""
        new_mul = """        cmp.w   #512,d7
        ble.s   .dy3
        move.w  #512,d7
.dy3:   move.l  (a3,d7.w*4),d2
        move.w  8(sp),d0
        sub.w   4(sp),d0
        ext.l   d0
        muls.l  d2,d0
        move.w  4(sp),d2"""
        raw_ep = raw_ep.replace(old_div, new_mul, 1)
        open(os.path.join(td, "eon_poly_player.i"), "w").write(raw_ep)

        # Dane palety (16 kolorow) + klatki przeskalowane do 640x480
        dlines = ["        even", "fluke_pal16:"]
        for r, g, b in pal[:16]:
            dlines.append(f"        dc.l ${(int(r)<<16)|(int(g)<<8)|int(b):06x}")
        dlines.append(f"fluke_frame_count: dc.w {len(frames)}")
        dlines.append("fluke_frame_table:")
        for i in range(len(frames)):
            dlines.append(f"        dc.l fk_f{i}")
        for i, polys in enumerate(frames):
            dlines.append(f"fk_f{i}:")
            for col, pts in polys:
                c16 = max(1, min(15, int(col)))
                spts = [(max(2, min(637, int(round(x * 2.0)))), max(2, min(477, int(round(y * 1.875))))) for x, y in pts]
                dlines.append(f"        dc.w {c16},{len(spts)}," + ",".join(f"{x},{y}" for x, y in spts))
            dlines.append("        dc.w -1")
        open(os.path.join(td, "fluke_data.i"), "w").write("\n".join(dlines) + "\n")

        main_asm = FLUKE_MAIN_ASM.replace("PAULA_PER", str(per)).replace("RECIP_TABLE_PLACEHOLDER", init_recip_asm())
        open(os.path.join(td, "fluke_main.s"), "w").write(main_asm)

        exe_out = os.path.join(td, exe_name)
        subprocess.run(
            ("vasmm68k_mot", "-m68020", "-DFULL_RES", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "fluke_main.s", "-o", exe_out),
            cwd=td, check=True
        )
        os.chmod(exe_out, 0o755)
        hs = parse_hunks(exe_out)
        for i, h in enumerate(hs):
            print(f"  Hunk {i}: type={hex(h['type'])} mem={h['mem']} size={h['size']}B rel={h['rel_sz']}B", flush=True)

        # 1. ZIP dla FS-UAE
        fz = os.path.join(td, "fsuae")
        os.makedirs(os.path.join(fz, "S"), exist_ok=True)
        shutil.copy2(exe_out, os.path.join(fz, exe_name))
        open(os.path.join(fz, "S", "startup-sequence"), "w").write(f"{exe_name}\n")
        zip_path = os.path.join(OUT_DIR, f"{pkg_name}_640x480p50_FSUAE.zip")
        mk_zip(zip_path, fz)

        # 2. LHA WHDLoad (ws_ExpMem = $00200000 = 2 MB!)
        h4_addr = (hs[0]["size"] + 4095) & ~4095
        rel_tmp = (h4_addr + hs[4]["size"] + 4095) & ~4095
        slv_src = SLAVE_FLUKE_TMPL.format(
            TITLE=title, EXE=exe_name,
            H4_ADDR=f"${h4_addr:08x}", REL_TMP=f"${rel_tmp:08x}",
            H0_SZ=hs[0]["size"], H0_OFF=hs[0]["off"],
            H1_SZ=hs[1]["size"], H1_OFF=hs[1]["off"],
            H3_SZ=hs[3]["size"], H3_OFF=hs[3]["off"],
            R0_SZ=hs[0]["rel_sz"], R0_OFF=hs[0]["rel_off"],
        )
        open(os.path.join(td, "slv.s"), "w").write(slv_src)
        pr = os.path.join(td, "lha_pkg")
        pd = os.path.join(pr, pkg_name)
        os.makedirs(pd, exist_ok=True)
        shutil.copy2(exe_out, os.path.join(pd, exe_name))
        subprocess.run(
            ("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", os.path.join(pd, f"{pkg_name}.slave")),
            cwd=td, check=True
        )
        open(os.path.join(pr, f"{pkg_name}.info"), "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={pkg_name}.slave", "NoMMU")))
        open(os.path.join(pd, f"{pkg_name}.info"), "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={pkg_name}.slave", "NoMMU")))
        lha_path = os.path.join(OUT_DIR, f"{pkg_name}_640x480p50.lha")
        mk_lha(lha_path, pr)
        sha1 = hashlib.sha1(open(lha_path, "rb").read()).hexdigest()
        print(f"  OK LHA: {lha_path} ({os.path.getsize(lha_path)} B, sha1={sha1})", flush=True)
        print(f"  OK ZIP: {zip_path} ({os.path.getsize(zip_path)} B)", flush=True)

if __name__ == "__main__":
    build_fluke("FLUKE_A1200", "FlukeA1200_AGA", "Altair - Fluke Tribute 640x480p50", f1.build_fluke_palette(), f1.generate_fluke_frames(720), 409, 15.0, f1.generate_stereo_audio)
    build_fluke("FLUKE2_A1200", "Fluke2_AGA", "FLUKE II - The Sequel 640x480p50", f2.build_fluke2_palette(), f2.generate_fluke2_frames(600), 328, 12.0, f2.generate_stereo_audio)
