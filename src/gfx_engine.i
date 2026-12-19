CIAAPRA equ $bfe001

sys_takeover:
        movem.l d0-d7/a0-a6,-(sp)
        lea     $dff000,a5
        move.w  #$7fff,$096(a5)
        move.w  #$7fff,$09a(a5)
        move.w  #$7fff,$09c(a5)
        move.l  #bpl_buf_a,d0
        move.l  #bpl_buf_b,d1
        lea     disp_bpl1(pc),a0
        lea     draw_bpl1(pc),a1
        moveq   #7,d2
.ib_lp: move.l  d0,(a0)+
        move.l  d1,(a1)+
        add.l   #38400,d0
        add.l   #38400,d1
        dbf     d2,.ib_lp
        bsr.w   swap_buffers
        move.l  #copper_list,$080(a5)
        move.w  d0,$088(a5)
        move.w  #$83cf,$096(a5)
        movem.l (sp)+,d0-d7/a0-a6
        moveq   #1,d0
        rts

sys_restore:
        move.w  #$000f,$dff096
        rts

wait_vbl:
        tst.b   swap_ready
        beq.s   .wv_w
        clr.b   swap_ready
        bsr.s   swap_buffers
.wv_w:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   .wv_w
        addq.l  #1,vbl_tick
        rts

swap_buffers:
        lea     disp_bpl1(pc),a0
        lea     draw_bpl1(pc),a1
        lea     cop_bpls,a2
        moveq   #7,d0
.sw_lp: move.l  (a0),d1
        move.l  (a1),(a0)+
        move.l  d1,(a1)+
        move.w  d1,6(a2)
        swap    d1
        move.w  d1,2(a2)
        addq.l  #8,a2
        dbf     d0,.sw_lp
        rts

load_aga_256_palette:
        movem.l d0-d4/a0-a2,-(sp)
        moveq   #0,d2
.wp_bk: move.w  d2,d0
        lsl.w   #8,d0
        lsl.w   #5,d0
        move.w  d0,d4
        or.w    #$0c00,d0               ; LOCT=0 (gorne 12 bitow)
        move.w  d0,$dff106
        lea     $dff180,a2
        move.l  a0,a1
        moveq   #31,d1
.wp_hi: move.b  (a1),d0
        and.w   #$00f0,d0
        lsl.w   #4,d0
        move.b  4(a1),d3
        and.w   #$00f0,d3
        or.w    d3,d0
        move.b  8(a1),d3
        lsr.w   #4,d3
        or.w    d3,d0
        move.w  d0,(a2)+
        lea     12(a1),a1
        dbf     d1,.wp_hi

        or.w    #$0e00,d4               ; LOCT=1 (dolne 12 bitow)
        move.w  d4,$dff106
        lea     $dff180,a2
        moveq   #31,d1
.wp_lo: move.b  (a0),d0
        and.w   #$000f,d0
        lsl.w   #8,d0
        move.b  4(a0),d3
        and.w   #$000f,d3
        lsl.w   #4,d3
        or.w    d3,d0
        move.b  8(a0),d3
        and.w   #$000f,d3
        or.w    d3,d0
        move.w  d0,(a2)+
        lea     12(a0),a0
        dbf     d1,.wp_lo

        addq.w  #1,d2
        cmp.w   #8,d2
        blt.w   .wp_bk
        move.w  #$0c00,$dff106
        movem.l (sp)+,d0-d4/a0-a2
        rts

vbl_tick:   dc.l 0
scr_ptr:    dc.l 0
gfx_base:   dc.l 0
swap_ready: dc.b 0,0

        section cop_chip,data_c
        even
copper_list:
        dc.w    $0106,$0c00,$010c,$0011,$01fc,$0003,$008e,$2c81,$0090,$1cc1
        dc.w    $0092,$0038,$0094,$00c8,$0108,$0050,$010a,$0050
        dc.w    $0102,$0000,$0104,$0024
cop_bpls:
        dc.w    $00e0,0,$00e2,0,$00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0,$00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0,$00f4,0,$00f6,0
        dc.w    $00f8,0,$00fa,0,$00fc,0,$00fe,0
        dc.w    $0100,$8210,$ffff,$fffe

        section bpl_chip,bss_c
        even
bpl_buf_a: ds.b 307200
bpl_buf_b: ds.b 307200
        section code,code
