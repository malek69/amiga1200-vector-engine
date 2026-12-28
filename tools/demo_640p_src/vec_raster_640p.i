; ============================================================================
; vec_raster_640p.i - Rasteryzer wielokatow XOR 640x480 bez bugow
; ============================================================================

play_vector_frame:
        movem.l d0-d5/a0-a2,-(sp)
        moveq   #0,d0
        move.w  cur_frame(pc),d0
        lea     vec_frame_table,a0
        move.l  (a0,d0.l*4),a0
        addq.l  #2,a0                   ; pomin kolor tla (opcjonalny)
.poly_loop:
        move.w  (a0)+,d0                ; op: 0/1 = bpl1, 2/3 = bpl2, <0 = koniec
        bmi.s   .frame_done
        move.l  a0,a1
        bsr.w   draw_polygon_mode
        moveq   #0,d1
        move.w  (a0)+,d1                ; liczba wierzcholkow
        lsl.l   #2,d1
        add.l   d1,a0
        bra.s   .poly_loop
.frame_done:
        movem.l (sp)+,d0-d5/a0-a2
        rts

init_fill_lut:
        movem.l d0-d6/a0,-(sp)
        lea     fill_lut,a0
        moveq   #0,d5
.cl:    moveq   #0,d4
.wl:    move.w  d5,d2
        moveq   #0,d3
        moveq   #15,d1
.bl:    btst    d1,d4
        sne     d0
        and.w   #1,d0
        eor.w   d0,d2
        or.w    d2,d0
        beq.s   .ns
        bset    d1,d3
.ns:    dbf     d1,.bl
        moveq   #0,d0
        tst.w   d2
        beq.s   .nc
        move.l  #$00010000,d0
.nc:    move.w  d3,d0
        move.l  d0,(a0)+
        addq.w  #1,d4
        bne.s   .wl
        addq.w  #1,d5
        cmp.w   #2,d5
        blo.s   .cl
        movem.l (sp)+,d0-d6/a0
        rts

draw_polygon_mode:
        movem.l d0-d7/a0/a2-a5,-(sp)
        move.w  d0,-(sp)
        move.w  (a1)+,d7
        cmp.w   #3,d7
        blo.w   .pa

        move.w  #639,bbox_x1
        move.w  #0,bbox_x2
        move.w  #479,bbox_y1
        move.w  #0,bbox_y2

        move.w  (a1)+,d0
        move.w  (a1)+,d1
        move.w  d0,d4
        move.w  d1,d5
        subq.w  #2,d7
.el:    move.w  (a1)+,d2
        move.w  (a1)+,d3
        bsr.w   .ed
        move.w  d2,d0
        move.w  d3,d1
        dbf     d7,.el
        move.w  d4,d2
        move.w  d5,d3
        bsr.w   .ed

        move.w  bbox_y1(pc),d2
        move.w  bbox_y2(pc),d3
        cmp.w   d2,d3
        blo.w   .pa
        ; Clamp bbox Y do [0, 479]
        tst.w   d2
        bpl.s   .by1_ok
        moveq   #0,d2
.by1_ok:
        cmp.w   #479,d3
        ble.s   .by2_ok
        move.w  #479,d3
.by2_ok:
        cmp.w   d2,d3
        blo.w   .pa

        ; Clamp bbox X do [0, 639] w slowach (0..39)
        move.w  bbox_x1(pc),d0
        tst.w   d0
        bpl.s   .bx1_ok
        moveq   #0,d0
.bx1_ok:
        cmp.w   #639,d0
        ble.s   .bx1_ok2
        move.w  #639,d0
.bx1_ok2:
        lsr.w   #4,d0

        move.w  bbox_x2(pc),d1
        tst.w   d1
        bpl.s   .bx2_ok
        moveq   #0,d1
.bx2_ok:
        cmp.w   #639,d1
        ble.s   .bx2_ok2
        move.w  #639,d1
.bx2_ok2:
        lsr.w   #4,d1
        cmp.w   #39,d1
        bge.s   .bx_ok
        addq.w  #1,d1
.bx_ok:
        cmp.w   d0,d1
        blo.w   .pa

        move.w  d1,d4
        sub.w   d0,d4                   ; liczba slow - 1
        move.w  d3,d5
        sub.w   d2,d5                   ; liczba linii - 1
        move.w  d2,d6
        mulu.w  #80,d6
        move.w  d0,d7
        add.w   d7,d7
        add.w   d7,d6
        lea     edge_buf,a0
        add.l   d6,a0

        move.w  (sp)+,d0
        btst    #1,d0                   ; op 2 lub 3 -> bpl2 (czerwien!)
        beq.s   .to_b1
        lea     fast_bpl2,a2
        move.b  #1,has_bpl2
        bra.s   .to
.to_b1:
        lea     fast_bpl1,a2
.to:
        add.l   d6,a2
        moveq   #80,d7
        sub.w   d4,d7
        sub.w   d4,d7
        subq.w  #2,d7
        lea     fill_lut,a3

        cnop    0,4
.yl:    moveq   #0,d1
        move.w  d4,d6
.xl:    moveq   #0,d2
        move.w  (a0),d2
        clr.w   (a0)+
        add.l   d1,d2
        move.l  (a3,d2.l*4),d3
        eor.w   d3,(a2)+
        swap    d3
        move.l  d3,d1
        swap    d1
        and.l   #$00010000,d1
        dbf     d6,.xl
        add.w   d7,a0
        add.w   d7,a2
        dbf     d5,.yl

        movem.l (sp)+,d0-d7/a0/a2-a5
        rts

.pa:    addq.l  #2,sp
        movem.l (sp)+,d0-d7/a0/a2-a5
        rts

; Krawedz (d0,d1) -> (d2,d3) z bezpiecznym klipowaniem Y [0,480) i X [0,639]
.ed:    movem.l d0-d7/a0,-(sp)
        cmp.w   d1,d3
        beq.w   .ex
        bgt.s   .ys
        exg     d0,d2
        exg     d1,d3
.ys:
        ; Odrzuc krawedz calkowicie poza ekranem Y
        cmp.w   #480,d1
        bge.w   .ex
        tst.w   d3
        ble.w   .ex

        ; Oblicz nachylenie dx/dy (16.16)
        move.w  d3,d6
        sub.w   d1,d6
        ext.l   d6
        move.w  d2,d7
        sub.w   d0,d7
        ext.l   d7
        swap    d7
        divs.l  d6,d7                   ; d7 = dx_step (16.16)

        swap    d0
        move.w  #$8000,d0               ; d0 = x_cur (16.16, +0.5)

        ; Klipuj gore (d1 < 0)
        tst.w   d1
        bpl.s   .cy_top
        neg.w   d1
        ext.l   d1
        muls.l  d7,d1
        add.l   d1,d0
        moveq   #0,d1
.cy_top:
        ; Klipuj dol (d3 > 480)
        cmp.w   #480,d3
        ble.s   .cy_bot
        move.w  #480,d3
.cy_bot:
        cmp.w   d1,d3
        ble.w   .ex

        ; Aktualizuj bbox Y
        cmp.w   bbox_y1(pc),d1
        bge.s   .ny1
        move.w  d1,bbox_y1
.ny1:   move.w  d3,d6
        subq.w  #1,d6
        cmp.w   bbox_y2(pc),d6
        ble.s   .ny2
        move.w  d6,bbox_y2
.ny2:
        ; Aktualizuj bbox X (z uwzglednieniem ewentualnego klipowania)
        move.l  d0,d4
        swap    d4
        move.w  d3,d6
        sub.w   d1,d6
        ext.l   d6
        move.l  d6,d5
        subq.l  #1,d5
        muls.l  d7,d5
        add.l   d0,d5
        swap    d5
        cmp.w   d4,d5
        bge.s   .xm
        exg     d4,d5
.xm:    cmp.w   bbox_x1(pc),d4
        bge.s   .nx1
        move.w  d4,bbox_x1
.nx1:   cmp.w   bbox_x2(pc),d5
        ble.s   .nx2
        move.w  d5,bbox_x2
.nx2:
        lea     edge_buf,a0
        move.w  d1,d4
        mulu.w  #80,d4
        add.l   d4,a0
        subq.w  #1,d6

        cnop    0,4
.sy:    move.l  d0,d4
        swap    d4
        tst.w   d4
        bpl.s   .sx0
        moveq   #0,d4
.sx0:   cmp.w   #639,d4
        ble.s   .sx1
        move.w  #639,d4
.sx1:   move.w  d4,d5
        lsr.w   #3,d5
        not.w   d4
        and.w   #7,d4
        bchg    d4,(a0,d5.w)
        add.l   d7,d0
        lea     80(a0),a0
        dbf     d6,.sy
.ex:    movem.l (sp)+,d0-d7/a0
        rts

; ----------------------------------------------------------------------------
; clear_fast_buffers - Czysci dokladnie 2 * 38400 B (1600 * 48 B, bez reszty!)
; ----------------------------------------------------------------------------
clear_fast_buffers:
        movem.l d0-d7/a0-a4,-(sp)
        lea     fast_bpl1+(BPL_SIZE*2),a0
        moveq   #0,d0
        moveq   #0,d1
        moveq   #0,d2
        moveq   #0,d3
        moveq   #0,d4
        moveq   #0,d5
        moveq   #0,d6
        sub.l   a1,a1
        sub.l   a2,a2
        sub.l   a3,a3
        sub.l   a4,a4
        move.w  #((BPL_SIZE*2)/48)-1,d7
        cnop    0,4
.cl_lp: movem.l d0-d6/a1-a4,-(a0)      ; 44 B
        move.l  d0,-(a0)                ;  4 B (razem 48 B)
        dbf     d7,.cl_lp
        movem.l (sp)+,d0-d7/a0-a4
        rts

; ----------------------------------------------------------------------------
; copy_fast_to_chip - Kopiuje dokladnie 38400 B (800 * 48 B, bez reszty!)
; Kopiuje bpl2 tylko gdy potrzebny (2x szybciej dla dem czarno-bialych!)
; ----------------------------------------------------------------------------
copy_fast_to_chip:
        movem.l d0-d7/a0-a5,-(sp)
        lea     fast_bpl1+BPL_SIZE,a0
        move.l  draw_bpl1(pc),a1
        add.l   #BPL_SIZE,a1
        bsr.s   .cp

        tst.b   has_bpl2
        bne.s   .cp_b2
        tst.b   bpl2_dirty
        beq.s   .cp_dn
        clr.b   bpl2_dirty
        bra.s   .cp_b2_go
.cp_b2:
        move.b  #1,bpl2_dirty
        clr.b   has_bpl2
.cp_b2_go:
        lea     fast_bpl2+BPL_SIZE,a0
        move.l  draw_bpl2(pc),a1
        add.l   #BPL_SIZE,a1
        bsr.s   .cp
.cp_dn:
        movem.l (sp)+,d0-d7/a0-a5
        rts

.cp:    move.w  #(BPL_SIZE/48)-1,d7
        cnop    0,4
.cpl:   sub.w   #48,a0
        sub.w   #48,a1
        movem.l (a0),d0-d6/a2-a5        ; 44 B
        movem.l d0-d6/a2-a5,(a1)
        move.l  44(a0),44(a1)           ;  4 B (razem 48 B)
        dbf     d7,.cpl
        rts
