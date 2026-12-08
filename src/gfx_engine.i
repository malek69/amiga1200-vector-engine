; src/gfx_engine.i - Sprzet AGA PAL 640x256 Hi-Res Non-Interlaced (256 kolorow, FMODE=3)
CUSTOM      equ $dff000
DMACONR     equ $002
INTENA      equ $09a
INTREQR     equ $01e
INTREQ      equ $09c
DMACON      equ $096
COP1LC      equ $080
COPJMP1     equ $088
BPLCON3     equ $106
COLOR00     equ $180
CIAAPRA     equ $bfe001

sys_takeover:
        movem.l d0-d7/a0-a6,-(sp)
        move.l  4.w,a6
        lea     .get_vbr(pc),a5
        jsr     -30(a6)
        move.l  d0,vbr_base
        jsr     -132(a6)
        lea     CUSTOM,a5
        move.w  #$7fff,DMACON(a5)
        move.w  #$7fff,INTENA(a5)
        move.w  #$7fff,INTREQ(a5)

        lea     bpl_buf_a,a0
        move.w  #20479,d0
        moveq   #0,d1
.cl_c:  move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl_c

        move.l  #bpl_buf_a+15,d0
        and.l   #$fffffff0,d0
        lea     disp_bpl1(pc),a0
        moveq   #7,d1
.sa:    move.l  d0,(a0)+
        add.l   #20480,d0
        dbf     d1,.sa

        move.l  #bpl_buf_b+15,d0
        and.l   #$fffffff0,d0
        lea     draw_bpl1(pc),a0
        moveq   #7,d1
.sb:    move.l  d0,(a0)+
        add.l   #20480,d0
        dbf     d1,.sb

        bsr.w   load_aga_palette_256
        bsr.w   swap_buffers
        lea     CUSTOM,a5
        move.l  #copper_list,COP1LC(a5)
        move.w  d0,COPJMP1(a5)
        move.w  #$83d0,DMACON(a5)
        move.l  vbr_base(pc),a0
        move.l  #vbl_irq_handler,$6c(a0)
        move.w  #$c020,INTENA(a5)
        movem.l (sp)+,d0-d7/a0-a6
        moveq   #1,d0
        rts
.get_vbr:
        movec   vbr,d0
        move.l  #$00000001,d1
        movec   d1,cacr
        rte

sys_restore:
        lea     CUSTOM,a5
        move.w  #$7fff,INTENA(a5)
        move.w  #$7fff,DMACON(a5)
        move.l  4.w,a6
        jsr     -138(a6)
        rts

load_aga_palette_256:
        movem.l d0-d6/a0-a2,-(sp)
        lea     CUSTOM,a1
        lea     aga_palette_24bit,a0
        moveq   #0,d0
.bk:    move.w  d0,d2
        lsl.w   #8,d2
        lsl.w   #5,d2
        move.w  d2,BPLCON3(a1)
        lea     COLOR00(a1),a2
        moveq   #31,d1
.hi:    move.l  (a0)+,d3
        move.l  d3,d4
        swap    d4
        and.w   #$f0,d4
        lsl.w   #4,d4
        move.w  d3,d5
        and.w   #$f000,d5
        lsr.w   #8,d5
        or.w    d5,d4
        move.w  d3,d5
        and.w   #$00f0,d5
        lsr.w   #4,d5
        or.w    d5,d4
        move.w  d4,(a2)+
        dbf     d1,.hi

        sub.l   #128,a0
        or.w    #$0200,d2
        move.w  d2,BPLCON3(a1)
        lea     COLOR00(a1),a2
        moveq   #31,d1
.lo:    move.l  (a0)+,d3
        move.l  d3,d4
        swap    d4
        and.w   #$0f,d4
        lsl.w   #8,d4
        move.w  d3,d5
        and.w   #$0f00,d5
        lsr.w   #4,d5
        or.w    d5,d4
        move.w  d3,d5
        and.w   #$000f,d5
        or.w    d5,d4
        move.w  d4,(a2)+
        dbf     d1,.lo

        addq.w  #1,d0
        cmp.w   #8,d0
        blt.s   .bk
        move.w  #$0c00,BPLCON3(a1)
        movem.l (sp)+,d0-d6/a0-a2
        rts

wait_vbl:
        move.l  vbl_tick(pc),d0
.wv_lp: cmp.l   vbl_tick(pc),d0
        beq.s   .wv_lp
        rts

swap_buffers:
        movem.l d0-d2/a0-a2,-(sp)
        lea     disp_bpl1(pc),a0
        lea     draw_bpl1(pc),a1
        lea     cop_bpl_ptrs,a2
        moveq   #7,d2
.sw:    move.l  (a0),d0
        move.l  (a1),d1
        move.l  d1,(a0)+
        move.l  d0,(a1)+
        move.w  d1,6(a2)
        swap    d1
        move.w  d1,2(a2)
        addq.l  #8,a2
        dbf     d2,.sw
        movem.l (sp)+,d0-d2/a0-a2
        rts

vbl_irq_handler:
        movem.l d0-d1/a0/a5,-(sp)
        lea     CUSTOM,a5
        move.w  INTREQR(a5),d0
        btst    #5,d0
        beq.s   .vx
        addq.l  #1,vbl_tick
        tst.b   swap_ready
        beq.s   .va
        bsr.w   swap_buffers
        clr.b   swap_ready
.va:    move.w  #$0020,INTREQ(a5)
.vx:    movem.l (sp)+,d0-d1/a0/a5
        rte

        even
vbl_tick:   dc.l 0
vbr_base:   dc.l 0
swap_ready: dc.b 0,0
aga_palette_24bit: ds.l 256

        section cop_chip,data_c
        even
copper_list:
        dc.w    $0106,$0c00,$01fc,$0003
        dc.w    $008e,$2c81,$0090,$2cc1 ; DIWSTRT / DIWSTOP (pelne 640x256 PAL Hi-Res)
        dc.w    $0092,$003c,$0094,$00c4 ; DDFSTRT / DDFSTOP (80 bajtow = 640 px przy FMODE=3)
        dc.w    $0108,$0000,$010a,$0000
        dc.w    $0102,$0000,$0104,$0000
cop_bpl_ptrs:
        dc.w    $00e0,0,$00e2,0,$00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0,$00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0,$00f4,0,$00f6,0
        dc.w    $00f8,0,$00fa,0,$00fc,0,$00fe,0
        dc.w    $0100,$8210             ; BPLCON0: HIRES + 8 bitplanow (256 kolorow, non-interlaced)
        dc.w    $0180,$0001
        dc.w    $ffff,$fffe

        section bpl_chip,bss_c
        even
bpl_buf_a:  ds.b 163840+32
bpl_buf_b:  ds.b 163840+32
        section code,code

wait_blitter:
        lea     CUSTOM,a5
        btst    #6,$002(a5)
.wb:    btst    #6,$002(a5)
        bne.s   .wb
        rts
