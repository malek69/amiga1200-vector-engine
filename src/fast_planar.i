; ============================================================================
; src/fast_planar.i - Ultraszybki Rasteryzer Planarny w Fast RAM + movem.l DMA
; 320x256, 4 bitplany (16 kolorow AGA), 100% bez migotania, 50.00 FPS PAL
; ============================================================================
        section code,code

; Czysci 4 bitplany w Fast RAM (40960 bajtow) przez movem.l
fast_clear_4planes:
        movem.l d0-d7/a0-a6,-(sp)
        lea     fast_bpl_buf+40960,a0
        moveq   #0,d0
        move.l  d0,d1
        move.l  d0,d2
        move.l  d0,d3
        move.l  d0,d4
        move.l  d0,d5
        move.l  d0,d6
        move.l  d0,d7
        movea.l d0,a1
        movea.l d0,a2
        movea.l d0,a3
        movea.l d0,a4
        movea.l d0,a5
        movea.l d0,a6
        move.w  #145,d0
.fcl:   REPT 5
        movem.l d1-d7/a1-a6,-(a0)       ; 13 * 4 = 52 bajty * 5 = 260 B
        ENDR
        move.l  d1,-(a0)
        move.l  d1,-(a0)
        move.l  d1,-(a0)
        move.l  d1,-(a0)
        move.l  d1,-(a0)                ; + 20 B = 280 B * 146 = 40880 B
        dbf     d0,.fcl
        REPT 20
        move.l  d1,-(a0)                ; + 80 B = 40960 B
        ENDR
        movem.l (sp)+,d0-d7/a0-a6
        rts

; Kopiuje 4 bitplany z Fast RAM -> aktywny ukryty bufor Chip RAM (draw_bpl1..4)
copy_fast_to_chip:
        movem.l d0-d7/a0-a6,-(sp)
        lea     fast_bpl_buf,a0
        lea     draw_bpl1(pc),a1
        moveq   #3,d7
.cp_pl: move.l  (a1)+,a2                ; cel w Chip RAM (10240 B)
        move.w  #212,d6                 ; 213 * 48 = 10224 B
.cp_lp: movem.l (a0)+,d0-d5/a3-a6       ; 10 * 4 = 40 B
        movem.l d0-d5/a3-a6,(a2)
        lea     40(a2),a2
        move.l  (a0)+,(a2)+
        move.l  (a0)+,(a2)+             ; + 8 B = 48 B
        dbf     d6,.cp_lp
        movem.l (a0)+,d0-d3             ; + 16 B = 10240 B
        movem.l d0-d3,(a2)
        dbf     d7,.cp_pl
        movem.l (sp)+,d0-d7/a0-a6
        rts

; Wypelnia wielokat z poly_scratch [count, x0, y0, ...] kolorem d6.b (1..15) w fast_bpl_buf
fast_fill_ngon:
        movem.l d0-d7/a0-a5,-(sp)
        lea     poly_scratch,a0
        move.w  (a0)+,d7
        cmp.w   #3,d7
        blt.w   .ff_exit

        ; Wyzeruj tablice krawedzi span_xmin / span_xmax dla Y=0..255
        lea     span_xmin,a1
        lea     span_xmax,a2
        move.l  #$01400140,d0           ; 320 (wartosc poczatkowa min)
        move.l  #$ffff0000,d1           ; -1 (wartosc poczatkowa max)
        moveq   #127,d2
.in_sp: move.l  d0,(a1)+
        move.l  d1,(a2)+
        dbf     d2,.in_sp

        ; Skanuj wszystkie krawedzie wielokata do span_xmin / span_xmax
        move.w  (a0),d0                 ; first_x
        move.w  2(a0),d1                ; first_y
        move.w  d0,-(sp)
        move.w  d1,-(sp)
        subq.w  #2,d7
.se_lp: move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0),d2
        move.w  2(a0),d3
        bsr.w   .scan_edge
        dbf     d7,.se_lp
        move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (sp)+,d3
        move.w  (sp)+,d2
        bsr.w   .scan_edge

        ; Rysuj poziome odcinki na 4 bitplanach w fast_bpl_buf
        lea     span_xmin,a0
        lea     span_xmax,a1
        lea     fast_bpl_buf,a2
        lea     left_masks(pc),a3
        lea     right_masks(pc),a4
        moveq   #0,d7                   ; Y = 0..255

.ylp:   move.w  (a0)+,d0                ; xl
        move.w  (a1)+,d1                ; xr
        cmp.w   d1,d0
        bgt.w   .ynx
        tst.w   d1
        blt.w   .ynx
        cmp.w   #319,d0
        bgt.w   .ynx
        tst.w   d0
        bge.s   .xl_ok
        moveq   #0,d0
.xl_ok: cmp.w   #319,d1
        ble.s   .xr_ok
        move.w  #319,d1
.xr_ok:
        ; Wylicz maske 32-bitowa dla przedzialu [xl..xr] w 10 slowach (320 px)
        move.w  d0,d2
        lsr.w   #5,d2                   ; slowo poczatkowe w0 (0..9)
        move.w  d1,d3
        lsr.w   #5,d3                   ; slowo koncowe w1 (0..9)
        and.w   #31,d0
        move.l  (a3,d0.w*4),d4          ; left_mask
        and.w   #31,d1
        move.l  (a4,d1.w*4),d5          ; right_mask

        move.w  d2,d0
        lsl.w   #2,d0
        lea     (a2,d0.w),a5            ; wskaznik na pierwsze slowo 32-bit w BPL1

        cmp.w   d2,d3
        bne.s   .multi_word

        ; Pojedyncze slowo 32-bitowe: maska = left_mask & right_mask
        and.l   d5,d4
        bsr.s   .write_span_word
        bra.s   .ynx

.multi_word:
        ; Lewy kraniec
        bsr.s   .write_span_word
        addq.l  #4,a5
        addq.w  #1,d2
        ; Pelne slowa 32-bitowe ($ffffffff) w srodku
        moveq   #-1,d4
.mid_w: cmp.w   d3,d2
        bge.s   .rgt_w
        bsr.s   .write_span_word
        addq.l  #4,a5
        addq.w  #1,d2
        bra.s   .mid_w
.rgt_w: ; Prawy kraniec
        move.l  d5,d4
        bsr.s   .write_span_word

.ynx:   lea     40(a2),a2
        addq.w  #1,d7
        cmp.w   #256,d7
        blo.w   .ylp

.ff_exit:
        movem.l (sp)+,d0-d7/a0-a5
        rts

; Zapisuje maske d4.l do 4 bitplanow pod (a5), 10240(a5), 20480(a5), 30720(a5) wg koloru d6.b
.write_span_word:
        move.l  d4,d0
        not.l   d0
        btst    #0,d6
        beq.s   .p0c
        or.l    d4,(a5)
        bra.s   .p1
.p0c:   and.l   d0,(a5)
.p1:    btst    #1,d6
        beq.s   .p1c
        or.l    d4,10240(a5)
        bra.s   .p2
.p1c:   and.l   d0,10240(a5)
.p2:    btst    #2,d6
        beq.s   .p2c
        or.l    d4,20480(a5)
        bra.s   .p3
.p2c:   and.l   d0,20480(a5)
.p3:    btst    #3,d6
        beq.s   .p3c
        or.l    d4,30720(a5)
        rts
.p3c:   and.l   d0,30720(a5)
        rts

.scan_edge:
        movem.l d0-d5/a0-a1,-(sp)
        cmp.w   d1,d3
        beq.s   .se_ret
        bgt.s   .se_ok
        exg     d0,d2
        exg     d1,d3
.se_ok: move.w  d3,d4
        sub.w   d1,d4                   ; dy > 0
        move.w  d2,d5
        sub.w   d0,d5                   ; dx
        swap    d5
        clr.w   d5
        ext.l   d4
        divs.l  d4,d5                   ; step_x
        swap    d0
        move.w  #$8000,d0
        lea     span_xmin,a0
        lea     span_xmax,a1
.se_l:  cmp.w   #255,d1
        bhi.s   .se_n
        move.l  d0,d2
        swap    d2
        cmp.w   (a0,d1.w*2),d2
        bge.s   .ck_x
        move.w  d2,(a0,d1.w*2)
.ck_x:  cmp.w   (a1,d1.w*2),d2
        ble.s   .se_n
        move.w  d2,(a1,d1.w*2)
.se_n:  add.l   d5,d0
        addq.w  #1,d1
        dbf     d4,.se_l
.se_ret:
        movem.l (sp)+,d0-d5/a0-a1
        rts

fast_line_4planes:
        movem.l d0-d7/a0-a3,-(sp)
        cmp.w   #319,d0
        bhi.w   .fl_end
        cmp.w   #319,d2
        bhi.w   .fl_end
        cmp.w   #255,d1
        bhi.w   .fl_end
        cmp.w   #255,d3
        bhi.w   .fl_end
        moveq   #1,d4
        sub.w   d0,d2
        bge.s   .dxp
        neg.w   d2
        moveq   #-1,d4
.dxp:   move.w  #40,d5
        sub.w   d1,d3
        bge.s   .dyp
        neg.w   d3
        move.w  #-40,d5
.dyp:   mulu.w  #40,d1
        move.w  d0,d7
        lsr.w   #3,d7
        add.w   d7,d1
        not.w   d0
        and.w   #7,d0
        lea     fast_bpl_buf,a0
        add.l   d1,a0
        cmp.w   d3,d2
        blt.s   .by_dom
        move.w  d2,d7
        move.w  d2,d1
        lsr.w   #1,d1
.bx_lp: bset    d0,(a0)
        bset    d0,10240(a0)
        bset    d0,20480(a0)
        bset    d0,30720(a0)
        sub.w   d4,d0
        cmp.w   #7,d0
        bls.s   .bx_st
        and.w   #7,d0
        add.w   d4,a0
.bx_st: sub.w   d3,d1
        bge.s   .bx_nx
        add.w   d2,d1
        add.w   d5,a0
.bx_nx: dbf     d7,.bx_lp
        bra.s   .fl_end
.by_dom:
        move.w  d3,d7
        move.w  d3,d1
        lsr.w   #1,d1
.by_lp: bset    d0,(a0)
        bset    d0,10240(a0)
        bset    d0,20480(a0)
        bset    d0,30720(a0)
        add.w   d5,a0
        sub.w   d2,d1
        bge.s   .by_nx
        add.w   d3,d1
        sub.w   d4,d0
        cmp.w   #7,d0
        bls.s   .by_nx
        and.w   #7,d0
        add.w   d4,a0
.by_nx: dbf     d7,.by_lp
.fl_end:
        movem.l (sp)+,d0-d7/a0-a3
        rts

        even
left_masks:
        dc.l $ffffffff
        dc.l $7fffffff
        dc.l $3fffffff
        dc.l $1fffffff
        dc.l $0fffffff
        dc.l $07ffffff
        dc.l $03ffffff
        dc.l $01ffffff
        dc.l $00ffffff
        dc.l $007fffff
        dc.l $003fffff
        dc.l $001fffff
        dc.l $000fffff
        dc.l $0007ffff
        dc.l $0003ffff
        dc.l $0001ffff
        dc.l $0000ffff
        dc.l $00007fff
        dc.l $00003fff
        dc.l $00001fff
        dc.l $00000fff
        dc.l $000007ff
        dc.l $000003ff
        dc.l $000001ff
        dc.l $000000ff
        dc.l $0000007f
        dc.l $0000003f
        dc.l $0000001f
        dc.l $0000000f
        dc.l $00000007
        dc.l $00000003
        dc.l $00000001
right_masks:
        dc.l $80000000
        dc.l $c0000000
        dc.l $e0000000
        dc.l $f0000000
        dc.l $f8000000
        dc.l $fc000000
        dc.l $fe000000
        dc.l $ff000000
        dc.l $ff800000
        dc.l $ffc00000
        dc.l $ffe00000
        dc.l $fff00000
        dc.l $fff80000
        dc.l $fffc0000
        dc.l $fffe0000
        dc.l $ffff0000
        dc.l $ffff8000
        dc.l $ffffc000
        dc.l $ffffe000
        dc.l $fffff000
        dc.l $fffff800
        dc.l $fffffc00
        dc.l $fffffe00
        dc.l $ffffff00
        dc.l $ffffff80
        dc.l $ffffffc0
        dc.l $ffffffe0
        dc.l $fffffff0
        dc.l $fffffff8
        dc.l $fffffffc
        dc.l $fffffffe
        dc.l $ffffffff
        section vec_fast,bss_p
        even
fast_bpl_buf: ds.b 40960
span_xmin:    ds.w 256
span_xmax:    ds.w 256
        section code,code
