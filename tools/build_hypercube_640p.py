#!/usr/bin/env python3
"""
build_hypercube_640p.py - Czysto matematyczne demo 3D (640x480 @ 50 FPS, 16 kol.)
w czystym M68k ASM (zero wideo!):
  Akt 0: 3D CUBE WIREFRAME (podwojna obracajaca sie kostka 3D z perspektywa)
  Akt 1: 3D OCTAHEDRON + RINGS (dwu-warstwowy szesciokąt / oktaedr 3D)
  Akt 2: 3D FIBONACCI SPHERE (160 punktow 3D na kuli z sortowaniem jasnosci Z!)
  Akt 3: 3D WARP STARFIELD (200 gwiazd 3D lecacych z glebi na kamere!)
"""
import math, os, shutil, subprocess, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "tools", "demo_640p_src")
OUT = os.path.join(REPO, "releases", "v2.0.9_super_hdf", "_stage", "HYPERCUBE_3D")

def gen_sincos_asm():
    vals = [int(round(math.sin(i * 2.0 * math.pi / 256.0) * 1024.0)) for i in range(256)]
    lines = ["sin_tab:"]
    for i in range(0, 256, 16):
        lines.append("        dc.w " + ",".join(str(v) for v in vals[i:i+16]))
    return "\n".join(lines) + "\n"

def gen_fib_sphere_asm(n=150):
    pts = []
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        y = 1.0 - (i / float(n - 1)) * 2.0
        r = math.sqrt(max(0.0, 1.0 - y * y))
        th = ga * i
        x = math.cos(th) * r
        z = math.sin(th) * r
        pts.append((int(round(x * 180)), int(round(y * 180)), int(round(z * 180))))
    lines = [f"NUM_SPH equ {n}", "sph_pts:"]
    for x, y, z in pts:
        lines.append(f"        dc.w {x},{y},{z}")
    return "\n".join(lines) + "\n"

def gen_stars_asm(n=160):
    # Deterministyczny generator LCG (powtarzalne piekne pole gwiazd!)
    seed = 0x1337BEEF
    def rnd():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        return seed
    lines = [f"NUM_STARS equ {n}", "stars_xyz:"]
    for _ in range(n):
        x = (rnd() % 560) - 280
        y = (rnd() % 420) - 210
        z = (rnd() % 240) + 16
        lines.append(f"        dc.w {x},{y},{z}")
    return "\n".join(lines) + "\n"

PAL_CYAN = [
    0x040710, 0x0a1c38, 0x123864, 0x1c5c94,
    0x2884c4, 0x38b0e8, 0x58d8ff, 0x98ecff,
    0xffffff, 0xff2868, 0xff6890, 0xffc040,
    0x40f0a0, 0x8060ff, 0x3050a0, 0xe0f8ff,
]
PAL_NEON = [
    0x06040e, 0x1c0c38, 0x441878, 0x8020b8,
    0xc830e0, 0xff3898, 0xff6850, 0xffb830,
    0xfff058, 0x58f878, 0x20e0d0, 0x28a0ff,
    0x6068ff, 0xb890ff, 0xf0e0ff, 0xffffff,
]

def pal_asm(name, p):
    return f"{name}:\n" + "\n".join(f"        dc.l ${c:06x}" for c in p)

def main():
    asm = f"""
        machine 68020
        section code,code

ACT_FRAMES equ 400

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_fail

        clr.l   frame_t
        clr.w   cur_act
        clr.b   exit_armed
        lea     pal_cyan,a0
        bsr.w   load_fluke_pal16

main_loop:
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
        move.l  frame_t(pc),d0
        divu.w  #ACT_FRAMES,d0
        and.w   #3,d0
        cmp.w   cur_act(pc),d0
        beq.s   .same_act
        move.w  d0,cur_act
        btst    #0,d0
        beq.s   .pc
        lea     pal_neon,a0
        bra.s   .lp
.pc:    lea     pal_cyan,a0
.lp:    bsr.w   load_fluke_pal16
.same_act:
        ; Wyczysc chunky_buf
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
        bsr.w   act_starfield
        bra.s   .present
.a0:    bsr.w   act_cube
        bra.s   .present
.a1:    bsr.w   act_octa
        bra.s   .present
.a2:    bsr.w   act_sphere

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
; Projekcja i obrot 3D (x,y,z) -> (sx, sy)
; Wejscie: d0=x, d1=y, d2=z, d5=angX, d6=angY
; Wyjscie: d0=sx, d1=sy, d2=zr (do koloru Z)
; ============================================================================
rot_proj_3d:
        movem.l d3-d7/a0-a1,-(sp)
        move.w  d0,p_x
        move.w  d1,p_y
        move.w  d2,p_z
        lea     sin_tab(pc),a0

        ; sin/cos angY (d6)
        move.w  d6,d7
        and.w   #255,d7
        move.w  (a0,d7.w*2),d3          ; sy
        add.w   #64,d7
        and.w   #255,d7
        move.w  (a0,d7.w*2),d4          ; cy

        ; x1 = (x*cy + z*sy) >> 10
        ; z1 = (-x*sy + z*cy) >> 10
        move.w  p_x(pc),d0
        muls.w  d4,d0
        move.w  p_z(pc),d1
        muls.w  d3,d1
        add.l   d1,d0
        asr.l   #8,d0
        asr.l   #2,d0
        move.w  d0,p_x1

        move.w  p_x(pc),d0
        neg.w   d0
        muls.w  d3,d0
        move.w  p_z(pc),d1
        muls.w  d4,d1
        add.l   d1,d0
        asr.l   #8,d0
        asr.l   #2,d0
        move.w  d0,p_z1

        ; sin/cos angX (d5)
        move.w  d5,d7
        and.w   #255,d7
        move.w  (a0,d7.w*2),d3          ; sx
        add.w   #64,d7
        and.w   #255,d7
        move.w  (a0,d7.w*2),d4          ; cx

        ; y2 = (y*cx - z1*sx) >> 10
        ; z2 = (y*sx + z1*cx) >> 10
        move.w  p_y(pc),d0
        muls.w  d4,d0
        move.w  p_z1(pc),d1
        muls.w  d3,d1
        sub.l   d1,d0
        asr.l   #8,d0
        asr.l   #2,d0
        move.w  d0,p_y2

        move.w  p_y(pc),d0
        muls.w  d3,d0
        move.w  p_z1(pc),d1
        muls.w  d4,d1
        add.l   d1,d0
        asr.l   #8,d0
        asr.l   #2,d0
        move.w  d0,p_z2

        ; perspektywa: dist = 420 + z2
        move.w  p_z2(pc),d2
        move.w  d2,d7
        add.w   #420,d2
        cmp.w   #64,d2
        bge.s   .dok
        moveq   #64,d2
.dok:
        move.w  p_x1(pc),d0
        ext.l   d0
        lsl.l   #8,d0
        add.l   d0,d0                   ; x * 512
        divs.w  d2,d0
        add.w   #320,d0

        move.w  p_y2(pc),d1
        ext.l   d1
        lsl.l   #8,d1
        add.l   d1,d1                   ; y * 512
        divs.w  d2,d1
        add.w   #240,d1

        move.w  d7,d2                   ; zwroc glebie z2
        movem.l (sp)+,d3-d7/a0-a1
        rts

; ============================================================================
; AKT 0: PODWOJNY SZESCIAN 3D (zewnetrzny + wewnetrzny)
; ============================================================================
act_cube:
        movem.l d0-d7/a0-a3,-(sp)
        move.l  frame_t(pc),d5
        move.w  d5,d6
        lsl.w   #1,d6                   ; angY = t*2
        ; Projekcja 8 wierzcholkow duzej kostki
        lea     cube_verts(pc),a0
        lea     proj_xy,a1
        moveq   #7,d7
.p1:    move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        bsr.w   rot_proj_3d
        move.w  d0,(a1)+
        move.w  d1,(a1)+
        dbf     d7,.p1
        ; 12 krawedzi
        lea     cube_edges(pc),a0
        lea     proj_xy,a1
        moveq   #11,d7
        moveq   #6,d4                   ; jasny cyjan
.e1:    move.w  (a0)+,d2
        move.w  (a0)+,d3
        move.w  0(a1,d2.w*4),d0
        move.w  2(a1,d2.w*4),d1
        move.w  0(a1,d3.w*4),d2
        move.w  2(a1,d3.w*4),d3
        bsr.w   draw_line_2px
        dbf     d7,.e1

        ; Mala kostka wewnetrzna (odwrotny obrot!)
        neg.w   d5
        neg.w   d6
        add.w   #40,d6
        lea     cube_verts(pc),a0
        lea     proj_xy,a1
        moveq   #7,d7
.p2:    move.w  (a0)+,d0
        asr.w   #1,d0
        move.w  (a0)+,d1
        asr.w   #1,d1
        move.w  (a0)+,d2
        asr.w   #1,d2
        bsr.w   rot_proj_3d
        move.w  d0,(a1)+
        move.w  d1,(a1)+
        dbf     d7,.p2
        lea     cube_edges(pc),a0
        lea     proj_xy,a1
        moveq   #11,d7
        moveq   #9,d4                   ; magenta/roz
.e2:    move.w  (a0)+,d2
        move.w  (a0)+,d3
        move.w  0(a1,d2.w*4),d0
        move.w  2(a1,d2.w*4),d1
        move.w  0(a1,d3.w*4),d2
        move.w  2(a1,d3.w*4),d3
        bsr.w   draw_line_2px
        dbf     d7,.e2
        movem.l (sp)+,d0-d7/a0-a3
        rts

; ============================================================================
; AKT 1: 3D OCTAHEDRON
; ============================================================================
act_octa:
        movem.l d0-d7/a0-a2,-(sp)
        move.l  frame_t(pc),d5
        lsl.w   #1,d5
        move.w  frame_t+2(pc),d6
        lea     octa_verts(pc),a0
        lea     proj_xy,a1
        moveq   #5,d7
.po:    move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        bsr.w   rot_proj_3d
        move.w  d0,(a1)+
        move.w  d1,(a1)+
        dbf     d7,.po
        lea     octa_edges(pc),a0
        lea     proj_xy,a1
        moveq   #11,d7
        moveq   #7,d4
.eo:    move.w  (a0)+,d2
        move.w  (a0)+,d3
        move.w  0(a1,d2.w*4),d0
        move.w  2(a1,d2.w*4),d1
        move.w  0(a1,d3.w*4),d2
        move.w  2(a1,d3.w*4),d3
        bsr.w   draw_line_2px
        dbf     d7,.eo
        movem.l (sp)+,d0-d7/a0-a2
        rts

; ============================================================================
; AKT 2: 3D FIBONACCI SPHERE (150 punktow 3D z glebia Z)
; ============================================================================
act_sphere:
        movem.l d0-d7/a0,-(sp)
        move.l  frame_t(pc),d5
        move.w  d5,d6
        lsl.w   #1,d6
        lea     sph_pts(pc),a0
        move.w  #NUM_SPH-1,d7
.sp:    move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        bsr.w   rot_proj_3d
        ; kolor z glebi z2 (-180..+180)
        move.w  #180,d4
        sub.w   d2,d4
        lsr.w   #5,d4
        addq.w  #2,d4
        cmp.w   #8,d4
        ble.s   .sc
        moveq   #8,d4
.sc:    bsr.w   draw_dot_4x4
        dbf     d7,.sp
        movem.l (sp)+,d0-d7/a0
        rts

; ============================================================================
; AKT 3: 3D WARP STARFIELD (160 gwiazd 3D)
; ============================================================================
act_starfield:
        movem.l d0-d7/a0,-(sp)
        lea     stars_xyz,a0
        move.w  #NUM_STARS-1,d7
.st:    move.w  (a0),d0                 ; x
        move.w  2(a0),d1                ; y
        move.w  4(a0),d2                ; z
        subq.w  #4,d2
        cmp.w   #12,d2
        bgt.s   .zo
        move.w  #248,d2
.zo:    move.w  d2,4(a0)
        addq.l  #6,a0
        ; projekcja
        ext.l   d0
        lsl.l   #7,d0
        divs.w  d2,d0
        add.w   #320,d0
        ext.l   d1
        lsl.l   #7,d1
        divs.w  d2,d1
        add.w   #240,d1
        move.w  #255,d4
        sub.w   d2,d4
        lsr.w   #5,d4
        addq.w  #2,d4
        cmp.w   #15,d4
        ble.s   .stc
        moveq   #15,d4
.stc:   bsr.w   draw_dot_4x4
        dbf     d7,.st
        movem.l (sp)+,d0-d7/a0
        rts

; d0=x, d1=y, d4=kolor
draw_dot_4x4:
        cmp.w   #2,d0
        blt.s   .dd_ex
        cmp.w   #636,d0
        bgt.s   .dd_ex
        cmp.w   #2,d1
        blt.s   .dd_ex
        cmp.w   #476,d1
        bgt.s   .dd_ex
        movem.l d0-d1/a0,-(sp)
        lea     chunky_buf,a0
        mulu.w  #640,d1
        add.l   d1,a0
        add.w   d0,a0
        move.b  d4,(a0)
        move.b  d4,1(a0)
        move.b  d4,2(a0)
        move.b  d4,640(a0)
        move.b  d4,641(a0)
        move.b  d4,642(a0)
        move.b  d4,1280(a0)
        move.b  d4,1281(a0)
        move.b  d4,1282(a0)
        movem.l (sp)+,d0-d1/a0
.dd_ex: rts

; Prosty, bezbledny Bresenham 2px (d0,d1) -> (d2,d3), kolor d4
draw_line_2px:
        movem.l d0-d7/a0,-(sp)
        move.w  d2,d5
        sub.w   d0,d5                   ; dx = x1-x0
        moveq   #1,d6                   ; sx
        tst.w   d5
        bpl.s   .dxp
        neg.w   d5
        moveq   #-1,d6
.dxp:   move.w  d3,d7
        sub.w   d1,d7                   ; dy = y1-y0
        move.w  #1,l_sy
        tst.w   d7
        bpl.s   .dyp
        neg.w   d7
        move.w  #-1,l_sy
.dyp:   move.w  d5,l_err
        sub.w   d7,l_err
        move.w  #700,l_cnt
.ll:    cmp.w   #1,d0
        blt.s   .sk
        cmp.w   #638,d0
        bgt.s   .sk
        cmp.w   #1,d1
        blt.s   .sk
        cmp.w   #478,d1
        bgt.s   .sk
        lea     chunky_buf,a0
        move.w  d1,l_tmp
        mulu.w  #640,d1
        add.l   d1,a0
        add.w   d0,a0
        move.b  d4,(a0)
        move.b  d4,1(a0)
        move.b  d4,640(a0)
        move.w  l_tmp(pc),d1
.sk:    cmp.w   d2,d0
        bne.s   .go
        cmp.w   d3,d1
        beq.s   .ldn
.go:    subq.w  #1,l_cnt
        bmi.s   .ldn
        move.w  d0,-(sp)                ; zachowaj x0
        move.w  l_err(pc),d0
        add.w   d0,d0                   ; d0 = e2 = 2 * err
        move.w  d7,l_tmp
        neg.w   l_tmp
        cmp.w   l_tmp(pc),d0
        ble.s   .n1
        sub.w   d7,l_err
        add.w   d6,(sp)                 ; x0 += sx
.n1:    cmp.w   d5,d0
        bge.s   .n2
        add.w   d5,l_err
        add.w   l_sy(pc),d1             ; y0 += sy
.n2:    move.w  (sp)+,d0
        bra.s   .ll
.ldn:   movem.l (sp)+,d0-d7/a0
        rts

        cnop    0,4
frame_t:     dc.l 0
cur_act:     dc.w 0
exit_armed:  dc.b 0
        even
p_x:   dc.w 0
p_y:   dc.w 0
p_z:   dc.w 0
p_x1:  dc.w 0
p_z1:  dc.w 0
p_y2:  dc.w 0
p_z2:  dc.w 0
l_sy:  dc.w 0
l_err: dc.w 0
l_e2:  dc.w 0
l_cnt: dc.w 0
l_tmp: dc.w 0
disp_bpl1:   dc.l 0
disp_bpl2:   dc.l 0
disp_bpl3:   dc.l 0
disp_bpl4:   dc.l 0
draw_bpl1:   dc.l 0
draw_bpl2:   dc.l 0
draw_bpl3:   dc.l 0
draw_bpl4:   dc.l 0
proj_xy:     ds.w 16

cube_verts:
        dc.w -110,-110,-110,  110,-110,-110,  110, 110,-110, -110, 110,-110
        dc.w -110,-110, 110,  110,-110, 110,  110, 110, 110, -110, 110, 110
cube_edges:
        dc.w 0,1, 1,2, 2,3, 3,0,  4,5, 5,6, 6,7, 7,4,  0,4, 1,5, 2,6, 3,7

octa_verts:
        dc.w 0,-150,0,  140,0,0,  0,0,140,  -140,0,0,  0,0,-140,  0,150,0
octa_edges:
        dc.w 0,1, 0,2, 0,3, 0,4,  5,1, 5,2, 5,3, 5,4,  1,2, 2,3, 3,4, 4,1

{pal_asm("pal_cyan", PAL_CYAN)}
{pal_asm("pal_neon", PAL_NEON)}
{gen_sincos_asm()}
{gen_fib_sphere_asm(150)}
{gen_stars_asm(160)}
        even
        include "gfx_astral_4bpl.i"

        section vec_fast,bss_p
        cnop    0,4
chunky_buf: ds.b 307200
        end
"""
    with tempfile.TemporaryDirectory() as td:
        shutil.copy2(os.path.join(SRC_DIR, "gfx_astral_4bpl.i"), os.path.join(td, "gfx_astral_4bpl.i"))
        open(os.path.join(td, "hypercube.s"), "w").write(asm)
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "hypercube.s", "-o", OUT), cwd=td, check=True)
        os.chmod(OUT, 0o755)
        print(f"OK HYPERCUBE_3D: {os.path.getsize(OUT)/1024:.1f} KB (100% matematyka 3D M68k ASM!)")

if __name__ == "__main__":
    main()
