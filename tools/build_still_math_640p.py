#!/usr/bin/env python3
"""
build_still_math_640p.py - Czysto matematyczne/proceduralne demo 640x480 @ 50 FPS
w M68k ASM (16 kolorow 24-bit, zero wideo!) inspirowane grupa Still (Malewitsch,
Square, Intrinsic Gravity).

Kompiluje: releases/v2.0.9_super_hdf/_stage/STILL_MATH (~8 KB!)
"""
import math, os, shutil, subprocess, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "tools", "demo_640p_src")
OUT = os.path.join(REPO, "releases", "v2.0.9_super_hdf", "_stage", "STILL_MATH")

def gen_sincos_asm():
    vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 1024.0)) for i in range(256)]
    lines = ["sin_tab:"]
    for i in range(0, 256, 16):
        lines.append("        dc.w " + ",".join(str(v) for v in vals[i:i+16]))
    return "\n".join(lines) + "\n"

# 4 palety 16-kolorowe 24-bit ($00RRGGBB) - po jednej na kazdy akt!
PAL_SQUARE = [
    0x06080f, 0x101828, 0x1c2840, 0x283c60,
    0x385888, 0x4c78b4, 0x649cd8, 0x84c4f4,
    0xb4e4ff, 0xf2f6ff, 0xff2848, 0xff6078,
    0xffd848, 0x40e8b8, 0x9060ff, 0xffffff,
]
PAL_MALEW = [
    0xf4efe4, 0x141414, 0xd82028, 0xf0b820,
    0x1848a0, 0x208860, 0xe86020, 0x383838,
    0x787870, 0xb8b0a0, 0xf8f6f0, 0x901820,
    0x103070, 0xd09018, 0x585850, 0x080808,
]
PAL_ORBIT = [
    0x060612, 0x180c30, 0x401070, 0x8018b0,
    0xd028e0, 0xff3088, 0xff5838, 0xffa820,
    0xf8f040, 0x60f058, 0x20e0c0, 0x2098ff,
    0x5060ff, 0xb090ff, 0xe8e0ff, 0xffffff,
]
PAL_SPIRAL = [
    0x05070e, 0xff2858, 0xff6028, 0xffa820,
    0xffe830, 0x98f030, 0x28e878, 0x20d8c8,
    0x2098ff, 0x4858ff, 0x9840ff, 0xe038e0,
    0xff58a8, 0xffc0d0, 0xb8e8ff, 0xffffff,
]

def pal_asm(name, p):
    return f"{name}:\n" + "\n".join(f"        dc.l ${c:06x}" for c in p)

def main():
    asm = f"""
        machine 68020
        section code,code

ACT_FRAMES equ 400                      ; 8 sekund na akt @ 50 FPS

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_fail

        clr.l   frame_t
        clr.w   cur_act
        clr.b   exit_armed
        clr.b   prev_key
        lea     pal_square,a0
        bsr.w   load_fluke_pal16

main_loop:
        ; Debounce wyjscia (czekaj az Fire/LMB/ESC puszcza po wejsciu z menu!)
        move.b  CIAAPRA,d0
        and.b   #$c0,d0
        cmp.b   #$c0,d0
        bne.s   .chk_arm
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        beq.s   .chk_arm
        move.b  #1,exit_armed
        bra.s   .do_act
.chk_arm:
        tst.b   exit_armed
        beq.s   .do_act
        cmp.b   #$c0,d0
        bne.w   do_exit
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        beq.w   do_exit

.do_act:
        ; Wylicz aktualny akt: (frame_t / 400) & 3
        move.l  frame_t(pc),d0
        divu.w  #ACT_FRAMES,d0
        and.w   #3,d0
        cmp.w   cur_act(pc),d0
        beq.s   .same_act
        move.w  d0,cur_act
        lea     pal_ptrs(pc),a0
        move.l  (a0,d0.w*4),a0
        bsr.w   load_fluke_pal16
.same_act:
        ; Wyczysc chunky_buf kolorem 0 (szybko movem/long)
        lea     chunky_buf,a0
        move.w  #(640*480/16)-1,d0
        moveq   #0,d1
.cl:    move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl

        move.w  cur_act(pc),d0
        cmp.w   #0,d0
        beq.s   .a0
        cmp.w   #1,d0
        beq.s   .a1
        cmp.w   #2,d0
        beq.s   .a2
        bsr.w   act_spiral
        bra.s   .present
.a0:    bsr.w   act_square_tunnel
        bra.s   .present
.a1:    bsr.w   act_malewitsch
        bra.s   .present
.a2:    bsr.w   act_orbital

.present:
        bsr.w   c2p_640x480_4bpl
        move.b  #1,swap_ready
        bsr.w   wait_vbl
        addq.l  #1,frame_t
        bra.w   main_loop

do_exit:
        bsr.w   sys_restore
exit_fail:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; ============================================================================
; AKT 0: SQUARE TUNNEL (koncentryczne obracajace sie ramki 3D)
; ============================================================================
act_square_tunnel:
        movem.l d0-d7/a0-a2,-(sp)
        move.l  frame_t(pc),d6
        moveq   #15,d7                  ; 16 kwadratow od tylu do przodu
.sq_lp:
        ; faza = (d7 * 16 + d6 * 2) & 255
        move.w  d6,d0
        lsl.w   #1,d0
        move.w  d7,d1
        lsl.w   #4,d1
        add.w   d1,d0
        and.w   #255,d0
        ; rozmiar = 24 + d0 * 2 (24..534)
        move.w  d0,d2
        add.w   d2,d2
        add.w   #24,d2                  ; half-size -> nie, pelny bok = d2
        lsr.w   #1,d2                   ; half = 12..267
        move.w  d2,d3                   ; ry = half
        ; kolor z glebi
        move.w  d0,d4
        lsr.w   #4,d4
        and.w   #15,d4
        bne.s   .ck
        moveq   #1,d4
.ck:    ; lekki ruch srodka (Lissajous)
        move.w  d6,d1
        add.w   d7,d1
        add.w   d7,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #5,d0                   ; -32..32
        add.w   #320,d0
        move.w  d0,d5                   ; cx
        move.w  d6,d1
        lsl.w   #1,d1
        add.w   d7,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #6,d0                   ; -16..16
        add.w   #240,d0                 ; cy
        ; narysuj ramke kwadratu grubosci 5px
        move.w  d5,d1
        sub.w   d2,d1                   ; x1
        move.w  d0,d3
        sub.w   d2,d3                   ; y1
        move.w  d2,d0
        add.w   d0,d0                   ; w = h = 2*half
        bsr.w   draw_rect_outline
        dbf     d7,.sq_lp
        movem.l (sp)+,d0-d7/a0-a2
        rts

; ============================================================================
; AKT 1: MALEWITSCH SUPREMATISM (plywajace czyste figury geometryczne)
; ============================================================================
act_malewitsch:
        movem.l d0-d7/a0-a2,-(sp)
        move.l  frame_t(pc),d6
        ; Czarny wielki prostokat
        move.w  d6,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #4,d0
        add.w   #160,d0
        move.w  #90,d1
        move.w  #190,d2
        move.w  #190,d3
        moveq   #1,d4
        bsr.w   fill_rect_clip
        ; Czerwony kwadrat (klasyk Malewicza!)
        move.w  d6,d1
        add.w   #64,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #3,d0
        add.w   #320,d0
        move.w  d6,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #5,d0
        add.w   #180,d0
        move.w  d0,d1
        move.w  #260,d0
        move.w  d6,d2
        and.w   #255,d2
        move.w  d2,d1
        bsr.w   get_sin
        asr.w   #4,d0
        add.w   #310,d0
        move.w  #140,d1
        move.w  #165,d2
        move.w  #165,d3
        moveq   #2,d4
        bsr.w   fill_rect_clip
        ; Zloty blok pionowy
        move.w  d6,d1
        lsl.w   #1,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #4,d0
        add.w   #240,d0
        move.w  d0,d1
        move.w  #440,d0
        move.w  #62,d2
        move.w  #210,d3
        moveq   #3,d4
        bsr.w   fill_rect_clip
        ; Kobaltowa belka pozioma
        move.w  d6,d1
        add.w   #128,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #3,d0
        add.w   #180,d0
        move.w  #325,d1
        move.w  #360,d2
        move.w  #46,d3
        moveq   #4,d4
        bsr.w   fill_rect_clip
        ; Pomaranczowy akcent
        move.w  d6,d1
        add.w   #192,d1
        and.w   #255,d1
        bsr.w   get_sin
        asr.w   #4,d0
        add.w   #80,d0
        move.w  #290,d1
        move.w  #96,d2
        move.w  #96,d3
        moveq   #6,d4
        bsr.w   fill_rect_clip
        movem.l (sp)+,d0-d7/a0-a2
        rts

; ============================================================================
; AKT 2: ORBITAL RINGS (Lissajous + wielokolorowe wezly)
; ============================================================================
act_orbital:
        movem.l d0-d7/a0-a2,-(sp)
        move.l  frame_t(pc),d6
        moveq   #63,d7                  ; 64 orbitujace kwadraty
.or_lp:
        move.w  d7,d1
        lsl.w   #2,d1
        add.w   d6,d1
        and.w   #255,d1
        bsr.w   get_sin
        muls.w  #250,d0
        asr.l   #8,d0
        asr.l   #2,d0
        add.w   #320,d0
        move.w  d0,d5                   ; x

        move.w  d7,d1
        mulu.w  #6,d1
        add.w   d6,d1
        add.w   d6,d1
        and.w   #255,d1
        bsr.w   get_sin
        muls.w  #195,d0
        asr.l   #8,d0
        asr.l   #2,d0
        add.w   #240,d0
        move.w  d0,d1                   ; y

        move.w  d5,d0
        sub.w   #14,d0
        sub.w   #14,d1
        move.w  #28,d2
        move.w  #28,d3
        move.w  d7,d4
        lsr.w   #2,d4
        add.w   #1,d4
        and.w   #15,d4
        bne.s   .okc
        moveq   #15,d4
.okc:   bsr.w   fill_rect_clip
        dbf     d7,.or_lp
        movem.l (sp)+,d0-d7/a0-a2
        rts

; ============================================================================
; AKT 3: GOLDEN SPIRAL (spirala Fermata - zloty kat!)
; ============================================================================
act_spiral:
        movem.l d0-d7/a0-a2,-(sp)
        move.l  frame_t(pc),d6
        move.w  #139,d7                 ; 140 elementow spirali
.sp_lp:
        ; kat = (d7 * 97 + d6 * 2) & 255   (97/256 ≈ 136.4 deg ≈ zloty kat!)
        move.w  d7,d1
        mulu.w  #97,d1
        add.w   d6,d1
        add.w   d6,d1
        and.w   #255,d1
        move.w  d1,d5
        bsr.w   get_sin                 ; sin(kat)
        move.w  d7,d2
        muls.w  #220,d2
        asr.l   #7,d2                   ; r = 0..240
        muls.w  d2,d0
        asr.l   #8,d0
        asr.l   #2,d0
        add.w   #240,d0
        move.w  d0,-(sp)                ; y

        move.w  d5,d1
        add.w   #64,d1
        and.w   #255,d1
        bsr.w   get_sin                 ; cos(kat)
        muls.w  d2,d0
        asr.l   #8,d0
        asr.l   #2,d0
        add.w   #320,d0                 ; x
        move.w  (sp)+,d1                ; y

        move.w  d7,d2
        lsr.w   #3,d2
        add.w   #8,d2                   ; rozmiar 8..25 px
        move.w  d2,d3
        lsr.w   #1,d2
        sub.w   d2,d0
        sub.w   d2,d1
        move.w  d3,d2
        move.w  d7,d4
        and.w   #15,d4
        bne.s   .sc
        moveq   #15,d4
.sc:    bsr.w   fill_rect_clip
        dbf     d7,.sp_lp
        movem.l (sp)+,d0-d7/a0-a2
        rts

; d1 = kat 0..255 -> d0 = sin * 1024
get_sin:
        lea     sin_tab(pc),a1
        move.w  (a1,d1.w*2),d0
        rts

; d1=x1, d3=y1, d0=w(=h), d4=kolor
draw_rect_outline:
        movem.l d0-d7,-(sp)
        move.w  d0,d5                   ; size
        move.w  d1,d6                   ; x1
        move.w  d3,d7                   ; y1 (tymczasowo)
        ; gora
        move.w  d6,d0
        move.w  d7,d1
        move.w  d5,d2
        move.w  #5,d3
        bsr.s   fill_rect_clip
        ; dol
        move.w  d6,d0
        move.w  d7,d1
        add.w   d5,d1
        subq.w  #5,d1
        move.w  d5,d2
        move.w  #5,d3
        bsr.s   fill_rect_clip
        ; lewo
        move.w  d6,d0
        move.w  d7,d1
        move.w  #5,d2
        move.w  d5,d3
        bsr.s   fill_rect_clip
        ; prawo
        move.w  d6,d0
        add.w   d5,d0
        subq.w  #5,d0
        move.w  d7,d1
        move.w  #5,d2
        move.w  d5,d3
        bsr.s   fill_rect_clip
        movem.l (sp)+,d0-d7
        rts

; Bezpieczny fill_rect z klipowaniem do [0,640) x [0,480)
; d0=x, d1=y, d2=w, d3=h, d4=kolor
fill_rect_clip:
        movem.l d0-d5/a0-a1,-(sp)
        tst.w   d2
        ble.s   .fr_dn
        tst.w   d3
        ble.s   .fr_dn
        tst.w   d0
        bpl.s   .x0ok
        add.w   d0,d2
        moveq   #0,d0
        tst.w   d2
        ble.s   .fr_dn
.x0ok:  move.w  d0,d5
        add.w   d2,d5
        cmp.w   #640,d5
        ble.s   .x1ok
        move.w  #640,d2
        sub.w   d0,d2
        ble.s   .fr_dn
.x1ok:  tst.w   d1
        bpl.s   .y0ok
        add.w   d1,d3
        moveq   #0,d1
        tst.w   d3
        ble.s   .fr_dn
.y0ok:  move.w  d1,d5
        add.w   d3,d5
        cmp.w   #480,d5
        ble.s   .y1ok
        move.w  #480,d3
        sub.w   d1,d3
        ble.s   .fr_dn
.y1ok:  lea     chunky_buf,a0
        move.w  d1,d5
        mulu.w  #640,d5
        add.l   d5,a0
        add.w   d0,a0
        subq.w  #1,d3
.fy:    move.l  a0,a1
        move.w  d2,d5
        subq.w  #1,d5
.fx:    move.b  d4,(a1)+
        dbf     d5,.fx
        lea     640(a0),a0
        dbf     d3,.fy
.fr_dn: movem.l (sp)+,d0-d5/a0-a1
        rts

        cnop    0,4
frame_t:     dc.l 0
cur_act:     dc.w 0
exit_armed:  dc.b 0
prev_key:    dc.b 0
disp_bpl1:   dc.l 0
disp_bpl2:   dc.l 0
disp_bpl3:   dc.l 0
disp_bpl4:   dc.l 0
draw_bpl1:   dc.l 0
draw_bpl2:   dc.l 0
draw_bpl3:   dc.l 0
draw_bpl4:   dc.l 0
pal_ptrs:    dc.l pal_square,pal_malew,pal_orbital,pal_spiral
{pal_asm("pal_square", PAL_SQUARE)}
{pal_asm("pal_malew", PAL_MALEW)}
{pal_asm("pal_orbital", PAL_ORBIT)}
{pal_asm("pal_spiral", PAL_SPIRAL)}
{gen_sincos_asm()}
        even
        include "gfx_astral_4bpl.i"

        section vec_fast,bss_p
        cnop    0,4
chunky_buf: ds.b 307200
        end
"""
    with tempfile.TemporaryDirectory() as td:
        shutil.copy2(os.path.join(SRC_DIR, "gfx_astral_4bpl.i"), os.path.join(td, "gfx_astral_4bpl.i"))
        open(os.path.join(td, "still_math.s"), "w").write(asm)
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "still_math.s", "-o", OUT), cwd=td, check=True)
        os.chmod(OUT, 0o755)
        print(f"OK STILL_MATH: {os.path.getsize(OUT)/1024:.1f} KB (100% matematyka M68k ASM!)")

if __name__ == "__main__":
    main()
