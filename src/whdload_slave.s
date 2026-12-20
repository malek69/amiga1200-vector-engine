        machine 68020
        section code,code
ws: moveq #-1,d0
        rts
        dc.b "WHDLOADS"
        dc.w 17,$002e
        dc.l $00200000,0
        dc.w _start-ws,0,0
        dc.b 0,$59
        dc.l $00780000
        dc.w	_n-ws,_c-ws,_i-ws,0
	dc.l	0
	dc.w	0,0
        dc.l 0
        dc.w 0,0
_n: dc.b "Vector Engine 3D AGA",0
_c: dc.b "malek69 & Gemini AI (2026)",0
_i: dc.b "AGA 640x480 Non-Interlaced | Clean Paula DMA Audio",10,"THEA1200 / Amiga 1200 WHDLoad Release",10,"Press Fire / LMB / ESC to Exit",0
_e: dc.b "VECTOR_ENGINE",0
        even
_start: lea rl(pc),a1
        move.l a0,(a1)
        move.l a0,a2
        lea $1000.w,a6
        move.l a6,4.w
        move.w #$0003,296(a6)
        move.w #$4ef9,-30(a6)
        lea s_sup(pc),a0
        move.l a0,-28(a6)
        move.w #$4ef9,-132(a6)
        lea s_rts(pc),a0
        move.l a0,-130(a6)
        move.w #$4ef9,-138(a6)
        move.l a0,-136(a6)
        move.w #$4ef9,-414(a6)
        move.l a0,-412(a6)
        move.w #$4ef9,-552(a6)
        lea s_opn(pc),a0
        move.l a0,-550(a6)
        lea $1400.w,a3
        lea s_cop(pc),a0
        move.l a0,38(a3)
        move.w #$4ef9,-222(a3)
        lea s_rts(pc),a0
        move.l a0,-220(a3)
        move.w #$4ef9,-456(a3)
        move.l a0,-454(a3)
        move.w #$4ef9,-462(a3)
        move.l a0,-460(a3)
        move.w #$4ef9,-270(a3)
        lea s_tof(pc),a0
        move.l a0,-268(a3)
        move.l #256,d0
        moveq #0,d1
        lea _e(pc),a0
        lea hdr(pc),a1
        jsr 76(a2)
        lea hdr(pc),a0
        cmp.l #$000003f3,(a0)+
        bne.w .ex
        addq.l #4,a0
        move.l (a0)+,d6
        cmp.l #32,d6
        bhi.w .ex
        addq.l #8,a0
        lea hb(pc),a3
        move.l #$00040000,d2
        lea ws(pc),a1
        move.l $20(a1),d3
        move.w d6,d7
        subq.w #1,d7
.al: move.l (a0)+,d0
        move.l d0,d1
        and.l #$3fffffff,d0
        lsl.l #2,d0
        addq.l #8,d0
        and.l #$fffffff8,d0
	move.w d6,d1
        subq.w #1,d1
        cmp.w d1,d7
        beq.s .af
        move.l d2,(a3)+
        add.l d0,d2
        bra.s .an
.af: move.l d3,(a3)+
        add.l d0,d3
.an: dbf d7,.al
        lea hdr(pc),a1
        sub.l a1,a0
        lea foff(pc),a1
        move.l a0,(a1)
        lea hb(pc),a3
        moveq #0,d5
.hl: cmp.w d6,d5
        bhs.w .rn
        bsr.w rd_l
        and.l #$0000ffff,d0
        cmp.w #$03e9,d0
        beq.s .cd
        cmp.w #$03ea,d0
        beq.s .cd
        cmp.w #$03eb,d0
        beq.s .db
        cmp.w #$03ec,d0
        beq.s .dr
        cmp.w #$03f2,d0
        bne.s .hl
        addq.w #1,d5
        bra.s .hl
.cd: bsr.w rd_l
        lsl.l #2,d0
        beq.s .hl
        move.l d0,d3
        move.l foff(pc),d1
        lea _e(pc),a0
        move.l (a3,d5.w*4),a1
        jsr 76(a2)
        lea foff(pc),a0
        add.l d3,(a0)
        bra.s .hl
.db: bsr.w rd_l
        move.l (a3,d5.w*4),a1
        tst.l d0
        beq.s .hl
.zb: clr.l (a1)+
        subq.l #1,d0
        bne.s .zb
        bra.s .hl
.dr: bsr.w rd_l
        move.l d0,d7
        beq.s .hl
        bsr.w rd_l
        move.l (a3,d0.l*4),d2
        move.l (a3,d5.w*4),a1
.rl: bsr.w rd_l
        add.l d2,(a1,d0.l)
        subq.l #1,d7
        bne.s .rl
        bra.s .dr
.rn: move.l #$00000808,d0
        move.l #$00000808,d1
        jsr 104(a2)
        move.l hb(pc),a0
        jsr (a0)
.ex: pea -1.w
        move.l rl(pc),a0
        jmp 4(a0)
rd_l: moveq #4,d0
        move.l foff(pc),d1
        lea _e(pc),a0
        lea hdr(pc),a1
        jsr 76(a2)
        lea foff(pc),a0
        addq.l #4,(a0)
        move.l hdr(pc),d0
        rts
s_opn: move.l #$1400,d0
s_rts: rts
s_sup: moveq #0,d0
        rts
s_tof: move.l $dff004,d0
        and.l #$1ff00,d0
        cmp.l #$12000,d0
        bne.s s_tof
        rts
s_cop: dc.l $01000200,$fffffffe
rl: dc.l 0
hb: dcb.l 32,0
foff: dc.l 0
hdr: dcb.l 64,0
        end
