; ============================================================================
; src/blitter_poly.i - Sprzetowy Blitter Area Fill & Clear (4 Bitplany AGA)
; ============================================================================
BLTCON0     equ $040
BLTCON1     equ $042
BLTAFWM     equ $044
BLTALWM     equ $046
BLTAPTH     equ $050
BLTDPTH     equ $054
BLTSIZE     equ $058
BLTAMOD     equ $064
BLTDMOD     equ $066
BLTADAT     equ $074

        section code,code

; Sprzetowe czyszczenie 4 bitplanow (4 * 10240 bajtow) Blitterem
blit_clear_4planes:
        movem.l d0/a0/a5,-(sp)
        lea     CUSTOM,a5
        lea     draw_bpl1(pc),a0
        moveq   #3,d0
.bc_lp: btst    #6,DMACONR(a5)
.wb1:   btst    #6,DMACONR(a5)
        bne.s   .wb1
        move.w  #$0100,BLTCON0(a5)
        clr.w   BLTCON1(a5)
        clr.w   BLTDMOD(a5)
        move.l  (a0)+,BLTDPTH(a5)
        move.w  #$4014,BLTSIZE(a5)      ; 256 wierszy * 20 slow (40 bajtow)
        dbf     d0,.bc_lp
        movem.l (sp)+,d0/a0/a5
        rts

; Wypelnia wielokat z poly_scratch [count, x0, y0, ...] kolorem d6.b (1..15)
; za pomoca sprzetowego Blitter Area Fill!
blit_fill_ngon:
        movem.l d0-d7/a0-a5,-(sp)
        lea     poly_scratch,a0
        move.w  (a0)+,d7
        cmp.w   #3,d7
        blt.w   .bf_exit

        ; 1. Znajdz bbox Y (ymin, ymax) oraz obetnij do 0..255
        move.w  #255,d4                 ; ymin
        moveq   #0,d5                   ; ymax
        move.l  a0,a1
        move.w  d7,d0
        subq.w  #1,d0
.bb_lp: addq.l  #2,a1
        move.w  (a1)+,d1
        tst.w   d1
        bge.s   .y0
        moveq   #0,d1
.y0:    cmp.w   #255,d1
        ble.s   .y1
        move.w  #255,d1
.y1:    cmp.w   d4,d1
        bge.s   .ck_hi
        move.w  d1,d4
.ck_hi: cmp.w   d5,d1
        ble.s   .bb_nx
        move.w  d1,d5
.bb_nx: dbf     d0,.bb_lp

        cmp.w   d4,d5
        ble.w   .bf_exit

        ; 2. Wyzeruj Blitterem pas wierszy ymin..ymax w buforze work_plane
        lea     CUSTOM,a5
        btst    #6,DMACONR(a5)
.wb2:   btst    #6,DMACONR(a5)
        bne.s   .wb2

        move.w  d5,d0
        sub.w   d4,d0
        addq.w  #1,d0                   ; height (liczba wierszy)
        move.w  d0,d1
        lsl.w   #6,d1
        or.w    #20,d1                  ; BLTSIZE = (height << 6) | 20 words

        move.w  d4,d2
        mulu.w  #40,d2
        lea     work_plane,a2
        add.l   d2,a2

        move.w  #$0100,BLTCON0(a5)
        clr.w   BLTCON1(a5)
        clr.w   BLTDMOD(a5)
        move.l  a2,BLTDPTH(a5)
        move.w  d1,BLTSIZE(a5)

        btst    #6,DMACONR(a5)
.wb3:   btst    #6,DMACONR(a5)
        bne.s   .wb3

        ; 3. Narysuj krawedzie wielokata (1 bit na wiersz!) w work_plane
        move.w  (a0),d0                 ; first_x
        move.w  2(a0),d1                ; first_y
        move.w  d0,-(sp)
        move.w  d1,-(sp)
        subq.w  #2,d7
.ed_lp: move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0),d2
        move.w  2(a0),d3
        bsr.w   .draw_fill_edge
        dbf     d7,.ed_lp
        move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (sp)+,d3                ; first_y
        move.w  (sp)+,d2                ; first_x
        bsr.w   .draw_fill_edge

        ; 4. Sprzetowy BLITTER AREA FILL (tryb descending: od dolu w gore)
        ; Adres ostatniego slowa pasa: work_plane + (ymax+1)*40 - 2
        move.w  d5,d2
        addq.w  #1,d2
        mulu.w  #40,d2
        subq.l  #2,d2
        lea     work_plane,a2
        add.l   d2,a2

        move.w  d5,d0
        sub.w   d4,d0
        addq.w  #1,d0
        lsl.w   #6,d0
        or.w    #20,d0                  ; BLTSIZE

        move.w  #$09f0,BLTCON0(a5)      ; D = A (kopiuj z wypelnieniem)
        move.w  #$0012,BLTCON1(a5)      ; EFE=1 (Exclusive Fill) + DESC=1
        move.l  #$ffffffff,BLTAFWM(a5)
        clr.w   BLTAMOD(a5)
        clr.w   BLTDMOD(a5)
        move.l  a2,BLTAPTH(a5)
        move.l  a2,BLTDPTH(a5)
        move.w  d0,BLTSIZE(a5)

        btst    #6,DMACONR(a5)
.wb4:   btst    #6,DMACONR(a5)
        bne.s   .wb4

        ; 5. Blitter OR wypelnionej maski na 4 bitplany wg bitow koloru d6.b
        move.w  d4,d2
        mulu.w  #40,d2
        lea     work_plane,a2
        add.l   d2,a2                   ; zrodlo (wypelniona maska)

        lea     draw_bpl1(pc),a3
        moveq   #0,d3                   ; indeks bitplanu 0..3
.pl_lp: move.l  (a3)+,a4
        add.l   d2,a4                   ; cel w bitplanie
        btst    d3,d6
        beq.s   .pl_clr

        ; Bit koloru = 1 -> D = A OR B (ustaw piksele wielokata)
        move.w  #$0dfc,BLTCON0(a5)
        bra.s   .pl_go
.pl_clr:
        ; Bit koloru = 0 -> D = (NOT A) AND B (wytnij dziure pod zasloniety wielokat!)
        move.w  #$0d0c,BLTCON0(a5)
.pl_go:
        clr.w   BLTCON1(a5)
        clr.w   BLTAMOD(a5)
        clr.w   $062(a5)                ; BLTBMOD = 0
        clr.w   BLTDMOD(a5)
        move.l  a2,BLTAPTH(a5)
        move.l  a4,$04c(a5)             ; BLTBPTH
        move.l  a4,BLTDPTH(a5)
        move.w  d0,BLTSIZE(a5)

        btst    #6,DMACONR(a5)
.wb5:   btst    #6,DMACONR(a5)
        bne.s   .wb5

        addq.w  #1,d3
        cmp.w   #4,d3
        blo.s   .pl_lp

.bf_exit:
        movem.l (sp)+,d0-d7/a0-a5
        rts

; Rysuje pojedynczy bit krawedzi na wiersz Y (od y_top do y_bot-1) dla Blitter Fill
.draw_fill_edge:
        movem.l d0-d5/a0,-(sp)
        cmp.w   d1,d3
        beq.s   .dfe_ret                ; poziome krawedzie pomijamy przy Fill!
        bgt.s   .dfe_ord
        exg     d0,d2
        exg     d1,d3
.dfe_ord:
        ; d1 = y_top, d3 = y_bot (y_top < y_bot)
        move.w  d3,d4
        sub.w   d1,d4                   ; dy > 0
        move.w  d2,d5
        sub.w   d0,d5                   ; dx
        swap    d5
        clr.w   d5
        ext.l   d4
        divs.l  d4,d5                   ; step_x (16.16)

        swap    d0
        move.w  #$8000,d0               ; cur_x (16.16)
        subq.w  #1,d4                   ; rysujemy dy wierszy (bez dolnego wierzcholka!)
        lea     work_plane,a0
.dfe_lp:
        cmp.w   #255,d1
        bhi.s   .dfe_nx
        move.l  d0,d2
        swap    d2                      ; x ekranowe
        tst.w   d2
        bge.s   .x_lo
        moveq   #0,d2
.x_lo:  cmp.w   #319,d2
        ble.s   .x_hi
        move.w  #319,d2
.x_hi:  move.w  d1,d3
        mulu.w  #40,d3
        move.w  d2,a1
        lsr.w   #3,d2
        add.w   d2,d3
        move.w  a1,d2
        not.w   d2
        and.w   #7,d2
        bchg    d2,(a0,d3.l)            ; XOR bitu krawedzi (bezpieczne przy stykach!)
.dfe_nx:
        add.l   d5,d0
        addq.w  #1,d1
        dbf     d4,.dfe_lp
.dfe_ret:
        movem.l (sp)+,d0-d5/a0
        rts

        section bpl_chip,bss_c
        even
work_plane: ds.b 10240+64
        section code,code

; Szybki Bresenham 4-bitplanowy dla ostrych konturow wektorowych (320x256)
; Wejscie: d0.w=x0, d1.w=y0, d2.w=x1, d3.w=y1, d6.b=kolor (0..15)
blit_line_4planes:
        movem.l d0-d7/a0-a4,-(sp)
        ; Proste odrzucenie poza 0..319 x 0..255
        cmp.w   #319,d0
        bhi.w   .bl_end
        cmp.w   #319,d2
        bhi.w   .bl_end
        cmp.w   #255,d1
        bhi.w   .bl_end
        cmp.w   #255,d3
        bhi.w   .bl_end

        moveq   #1,d4                   ; sx
        sub.w   d0,d2                   ; dx
        bge.s   .dxp
        neg.w   d2
        moveq   #-1,d4
.dxp:   move.w  #40,d5                  ; sy = 40 bajtow/wiersz
        sub.w   d1,d3                   ; dy
        bge.s   .dyp
        neg.w   d3
        move.w  #-40,d5
.dyp:   mulu.w  #40,d1
        move.w  d0,d7
        lsr.w   #3,d7
        add.w   d7,d1                   ; offset bajtu
        not.w   d0
        and.w   #7,d0                   ; numer bitu (7..0)

        move.l  draw_bpl1(pc),a0
        add.l   d1,a0
        move.l  draw_bpl2(pc),a1
        add.l   d1,a1
        move.l  draw_bpl3(pc),a2
        add.l   d1,a2
        move.l  draw_bpl4(pc),a3
        add.l   d1,a3

        cmp.w   d3,d2
        blt.s   .by_dom

        ; Os X dominujaca
        move.w  d2,d7                   ; licznik = dx
        move.w  d2,d1
        lsr.w   #1,d1                   ; err = dx / 2
.bx_lp: bset    d0,(a0)
        bset    d0,(a1)
        bset    d0,(a2)
        bset    d0,(a3)
        sub.w   d4,d0
        cmp.w   #7,d0
        bls.s   .bx_st
        and.w   #7,d0
        add.w   d4,a0
        add.w   d4,a1
        add.w   d4,a2
        add.w   d4,a3
.bx_st: sub.w   d3,d1
        bge.s   .bx_nx
        add.w   d2,d1
        add.w   d5,a0
        add.w   d5,a1
        add.w   d5,a2
        add.w   d5,a3
.bx_nx: dbf     d7,.bx_lp
        bra.s   .bl_end

.by_dom:
        move.w  d3,d7                   ; licznik = dy
        move.w  d3,d1
        lsr.w   #1,d1
.by_lp: bset    d0,(a0)
        bset    d0,(a1)
        bset    d0,(a2)
        bset    d0,(a3)
        add.w   d5,a0
        add.w   d5,a1
        add.w   d5,a2
        add.w   d5,a3
        sub.w   d2,d1
        bge.s   .by_nx
        add.w   d3,d1
        sub.w   d4,d0
        cmp.w   #7,d0
        bls.s   .by_nx
        and.w   #7,d0
        add.w   d4,a0
        add.w   d4,a1
        add.w   d4,a2
        add.w   d4,a3
.by_nx: dbf     d7,.by_lp

.bl_end:
        movem.l (sp)+,d0-d7/a0-a4
        rts
