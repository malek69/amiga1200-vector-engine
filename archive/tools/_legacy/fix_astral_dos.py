#!/usr/bin/env python3
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_lha
from pack_640x480 import sync_xml

SLAVE_AF = """        machine 68020
        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0036
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    $00680000
        dc.w    _n-ws,_c-ws,_i-ws,0
        dc.l    0
        dc.w    0,0
_n:     dc.b    "Astral Frontier: Solaris AGA",0
_c:     dc.b    "malek69 | 640x480 Non-Interlaced AGA",0
_i:     dc.b    "THEA1200 / Amiga 1200 WHDLoad Release",0
_e:     dc.b    "AstralFrontier",0
        even
rl:     dc.l    0
hb:     dcb.l   8,0
f_open: dc.w    0,0
f_size: dc.l    0
f_pos:  dc.l    0
f_name: dcb.b   128,0
_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        lea     $1000.w,a6
        move.l  a6,4.w
        move.w  #$0003,296(a6)
        lea     s_sup(pc),a0
        move.w  #$4ef9,-30(a6)
        move.l  a0,-28(a6)
        lea     s_rts(pc),a0
        move.w  #$4ef9,-132(a6)
        move.l  a0,-130(a6)
        move.w  #$4ef9,-138(a6)
        move.l  a0,-136(a6)
        move.w  #$4ef9,-414(a6)
        move.l  a0,-412(a6)
        lea     s_opn(pc),a0
        move.w  #$4ef9,-552(a6)
        move.l  a0,-550(a6)
        ; GfxBase ($1400.w)
        lea     $1400.w,a3
        lea     s_cop(pc),a0
        move.l  a0,38(a3)
        lea     s_rts(pc),a0
        move.w  #$4ef9,-222(a3)
        move.l  a0,-220(a3)
        move.w  #$4ef9,-456(a3)
        move.l  a0,-454(a3)
        move.w  #$4ef9,-462(a3)
        move.l  a0,-460(a3)
        lea     s_tof(pc),a0
        move.w  #$4ef9,-270(a3)
        move.l  a0,-268(a3)
        ; DosBase ($1800.w) -> Open(-30), Close(-36), Read(-42), Write(-48), Seek(-66)
        lea     $1800.w,a3
        lea     d_open(pc),a0
        move.w  #$4ef9,-30(a3)
        move.l  a0,-28(a3)
        lea     d_close(pc),a0
        move.w  #$4ef9,-36(a3)
        move.l  a0,-34(a3)
        lea     d_read(pc),a0
        move.w  #$4ef9,-42(a3)
        move.l  a0,-40(a3)
        lea     d_write(pc),a0
        move.w  #$4ef9,-48(a3)
        move.l  a0,-46(a3)
        lea     d_seek(pc),a0
        move.w  #$4ef9,-66(a3)
        move.l  a0,-64(a3)
        ; Wczytaj AstralFrontier pod ExpMem + $00200000 i rozpakuj hunki
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #$00200000,a1
        jsr     8(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #$00200000,a0
        cmp.l   #$000003f3,(a0)+
        bne.w   .ex
        addq.l  #4,a0
        move.l  (a0)+,d6
        addq.l  #8,a0
        move.l  #$00040000,d3
        lea     ws(pc),a1
        move.l  $20(a1),d4
        lea     hb(pc),a3
        move.w  d6,d7
        subq.w  #1,d7
.al:    move.l  (a0)+,d0
        move.l  d0,d1
        and.l   #$3fffffff,d1
        lsl.l   #2,d1
        add.l   #16,d1
        and.l   #$fffffff0,d1
        btst    #30,d0
        beq.s   .fa
        move.l  d3,(a3)+
        add.l   d1,d3
        bra.s   .an
.fa:    move.l  d4,(a3)+
        add.l   d1,d4
.an:    dbf     d7,.al
        lea     hb(pc),a3
        moveq   #0,d5
.hl:    cmp.w   d6,d5
        bhs.s   .rn
        move.l  (a0)+,d0
        and.l   #$0000ffff,d0
        cmp.w   #$03e9,d0
        beq.s   .cd
        cmp.w   #$03ea,d0
        beq.s   .cd
        cmp.w   #$03eb,d0
        beq.s   .db
        cmp.w   #$03ec,d0
        beq.s   .dr
        cmp.w   #$03f2,d0
        bne.s   .hl
        addq.w  #1,d5
        bra.s   .hl
.cd:    move.l  (a0)+,d1
        move.l  (a3,d5.w*4),a1
        tst.l   d1
        beq.s   .hl
.cl:    move.l  (a0)+,(a1)+
        subq.l  #1,d1
        bne.s   .cl
        bra.s   .hl
.db:    move.l  (a0)+,d1
        move.l  (a3,d5.w*4),a1
        tst.l   d1
        beq.s   .hl
.zb:    clr.l   (a1)+
        subq.l  #1,d1
        bne.s   .zb
        bra.s   .hl
.dr:    move.l  (a0)+,d7
        beq.s   .hl
        move.l  (a0)+,d0
        move.l  (a3,d0.w*4),d2
        move.l  (a3,d5.w*4),a1
.rl:    move.l  (a0)+,d4
        add.l   d2,(a1,d4.l)
        subq.l  #1,d7
        bne.s   .rl
        bra.s   .dr
.rn:    movec   cacr,d0
        or.w    #$0808,d0
        movec   d0,cacr
        move.l  hb(pc),a0
        jsr     (a0)
.ex:    pea     -1.w
        move.l  rl(pc),a0
        jmp     4(a0)
s_opn:  cmp.b   #'d',(a1)
        beq.s   .dos
        move.l  #$1400,d0
        rts
.dos:   move.l  #$1800,d0
        rts
d_open: movem.l d1-d3/a0-a2,-(sp)
        move.l  d1,a0
        lea     f_name(pc),a1
        moveq   #126,d0
.cp:    move.b  (a0)+,(a1)+
        dbeq    d0,.cp
        clr.b   (a1)
        lea     f_name(pc),a0
        move.l  rl(pc),a2
        jsr     36(a2)                  ; resload_GetFileSize
        tst.l   d0
        beq.s   .fail
        lea     f_size(pc),a0
        move.l  d0,(a0)
        lea     f_pos(pc),a0
        clr.l   (a0)
        movem.l (sp)+,d1-d3/a0-a2
        moveq   #1,d0                   ; valid pseudo-handle = 1
        rts
.fail:  movem.l (sp)+,d1-d3/a0-a2
        moveq   #0,d0
        rts
d_close:
        moveq   #1,d0
        rts
d_write:
        move.l  d3,d0
        rts
d_read: movem.l d1-d4/a0-a2,-(sp)
        move.l  f_size(pc),d0
        sub.l   f_pos(pc),d0
        ble.s   .eof
        cmp.l   d0,d3
        ble.s   .okl
        move.l  d0,d3
.okl:   move.l  d3,d0                   ; len
        move.l  f_pos(pc),d1            ; offset
        lea     f_name(pc),a0
        move.l  d2,a1                   ; dst buf
        move.l  rl(pc),a2
        jsr     76(a2)                  ; resload_LoadFileOffset
        lea     f_pos(pc),a0
        add.l   d3,(a0)
        move.l  d3,d0
        movem.l (sp)+,d1-d4/a0-a2
        rts
.eof:   movem.l (sp)+,d1-d4/a0-a2
        moveq   #0,d0
        rts
d_seek: movem.l d1-d3/a0,-(sp)
        move.l  f_pos(pc),d0
        tst.l   d3
        blt.s   .beg
        beq.s   .cur
        move.l  f_size(pc),d1
        add.l   d2,d1
        bra.s   .set
.beg:   move.l  d2,d1
        bra.s   .set
.cur:   move.l  d0,d1
        add.l   d2,d1
.set:   lea     f_pos(pc),a0
        move.l  d1,(a0)
        movem.l (sp)+,d1-d3/a0
        rts
s_rts:  rts
s_sup:  moveq   #0,d0
        rts
s_tof:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   s_tof
        rts
s_cop:  dc.l    $01000200,$fffffffe
        end
"""

usb = "/run/media/malek69/EBF6-F1CB"
for fn in ["AstralFrontier_Solaris_AGA_PL.lha", "AstralFrontier_Solaris_AGA_EN.lha"]:
    arc = os.path.join(usb, fn)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["lha", "x", "-q", arc], cwd=td, check=True)
        open(f"{td}/slv.s", "w").write(SLAVE_AF)
        slv_out = f"{td}/AstralFrontier_OpenSpace_AGA/AstralFrontier_OpenSpace_AGA.slave"
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", slv_out), cwd=td, check=True)
        mk_lha(arc, td)
        print("OK (dos.library WHDLoad):", fn)

sync_xml()
