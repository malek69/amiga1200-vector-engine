; ============================================================================
; gfx_640p_4bpl.i - Bare-Metal AGA 640x480 Non-Interlaced @ 50.02 Hz (4 bpl / 16 kol.)
; ============================================================================
; Zweryfikowana geometria z Amiberry v8.6.1:
;   BEAMCON0=$5BB0, HTOTAL=$0071, VTOTAL=$026D (622 linie -> 50.02 Hz, ~31.11 kHz)
;   BPLCON0=$4241 (4 bitplany, COLOR, SHRES, ECSENA=1, ZERO przeplotu!)
;   FMODE=$0003, BPL1MOD=BPL2MOD=$0000

CUSTOM      equ $dff000
INTREQR     equ $01e
INTREQ      equ $09c
INTENA      equ $09a
DMACON      equ $096
CIAAPRA     equ $bfe001
BPL_W       equ 640
BPL_H       equ 480
BPL_ROW     equ 80
BPL_SIZE    equ BPL_ROW*BPL_H           ; 38400 B na bitplan

sys_takeover:
        movem.l d1-d7/a0-a6,-(sp)
        move.l  4.w,a6
        lea     gfx_name(pc),a1
        moveq   #39,d0
        jsr     -552(a6)                ; OpenLibrary("graphics.library", 39)
        move.l  d0,gfx_base
        beq.w   .st_fail

        move.l  d0,a6
        move.l  34(a6),old_acti_view
        moveq   #15,d0
        jsr     -888(a6)                ; SetChipRev(SETCHIPREV_AA)

        sub.l   a1,a1
        jsr     -222(a6)                ; LoadView(NULL)
        jsr     -270(a6)                ; WaitTOF()
        jsr     -270(a6)                ; WaitTOF()
        jsr     -456(a6)                ; OwnBlitter()
        jsr     -228(a6)                ; WaitBlit()

        ; Wyczysc oba bufory podwojnego buforowania (2 * 4 * 38400 = 307200 B)
        lea     bpl_buf_a,a0
        move.l  #(BPL_SIZE*8)/4-1,d0
.st_cl: clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .st_cl

        move.l  #bpl_buf_a,disp_bpl1
        move.l  #bpl_buf_a+BPL_SIZE,disp_bpl2
        move.l  #bpl_buf_a+BPL_SIZE*2,disp_bpl3
        move.l  #bpl_buf_a+BPL_SIZE*3,disp_bpl4
        move.l  #bpl_buf_b,draw_bpl1
        move.l  #bpl_buf_b+BPL_SIZE,draw_bpl2
        move.l  #bpl_buf_b+BPL_SIZE*2,draw_bpl3
        move.l  #bpl_buf_b+BPL_SIZE*3,draw_bpl4
        bsr.w   swap_buffers

        lea     CUSTOM,a5
        move.w  #$7fff,DMACON(a5)
        move.w  #$7fff,INTENA(a5)
        move.w  #$7fff,INTREQ(a5)

        ; Zweryfikowane w Amiberry v8.6.1: TRUE AGA 640x480p @ 50.02 Hz (~31.11 kHz)
        move.w  #$5bb0,$1dc(a5)         ; BEAMCON0: HARDDIS|VARVBEN|LOLDIS|VARVSYEN|VARHSYEN|VARBEAMEN|PAL|VARCSYEN
        move.w  #$0071,$1c0(a5)         ; HTOTAL = 113 (114 CCK -> 31113.1 Hz)
        move.w  #$0016,$1c2(a5)         ; HSSTOP
        move.w  #$0701,$1c4(a5)         ; HBSTRT
        move.w  #$0014,$1c6(a5)         ; HBSTOP
        move.w  #$026d,$1c8(a5)         ; VTOTAL = 621 (622 linie -> 50.02 Hz)
        move.w  #$0042,$1ca(a5)         ; VSSTOP
        move.w  #$026c,$1cc(a5)         ; VBSTRT
        move.w  #$008b,$1ce(a5)         ; VBSTOP
        move.w  #$0008,$1de(a5)         ; HSSTRT
        move.w  #$0036,$1e0(a5)         ; VSSTRT
        move.w  #$0041,$1e2(a5)         ; HCENTER

        move.l  #copper_list,$080(a5)
        clr.w   $088(a5)
        move.w  #$83c0,DMACON(a5)       ; DMAEN | BPLEN | COPEN

        movem.l (sp)+,d1-d7/a0-a6
        moveq   #1,d0
        rts

.st_fail:
        movem.l (sp)+,d1-d7/a0-a6
        moveq   #0,d0
        rts

sys_restore:
        movem.l d0-d7/a0-a6,-(sp)
        lea     CUSTOM,a5
        move.w  #$7fff,DMACON(a5)
        move.w  #$7fff,INTENA(a5)
        move.w  #$7fff,INTREQ(a5)
        move.l  gfx_base(pc),d0
        beq.s   .sr_dn
        move.l  d0,a6
        move.l  38(a6),$080(a5)         ; gb_copinit
        clr.w   $088(a5)
        move.l  old_acti_view(pc),a1
        jsr     -222(a6)                ; LoadView(old)
        jsr     -270(a6)                ; WaitTOF()
        jsr     -228(a6)                ; WaitBlit()
        jsr     -462(a6)                ; DisownBlitter()
        move.l  gfx_base(pc),a1
        move.l  4.w,a6
        jsr     -414(a6)                ; CloseLibrary()
        clr.l   gfx_base
.sr_dn:
        movem.l (sp)+,d0-d7/a0-a6
        rts

; Laduje 16 kolorow 24-bit ($00RRGGBB) z a0 do copperlisty (gorne + dolne nibble AGA)
load_fluke_pal16:
        movem.l d0-d5/a0-a2,-(sp)
        lea     cop_pal_hi,a1
        lea     cop_pal_lo,a2
        moveq   #15,d5
.lp:    move.l  (a0)+,d0
        ; R=(d0>>16)&ff, G=(d0>>8)&ff, B=d0&ff
        move.w  d0,d3
        and.w   #$00ff,d3               ; B
        lsr.l   #8,d0
        move.w  d0,d2
        and.w   #$00ff,d2               ; G
        lsr.l   #8,d0
        move.w  d0,d1
        and.w   #$00ff,d1               ; R
        ; Gorne nibble -> (a1)
        move.w  d1,d4
        and.w   #$00f0,d4
        lsl.w   #4,d4
        move.w  d2,d0
        and.w   #$00f0,d0
        or.w    d0,d4
        move.w  d3,d0
        lsr.w   #4,d0
        or.w    d0,d4
        move.w  d4,2(a1)
        addq.l  #4,a1
        ; Dolne nibble -> (a2)
        move.w  d1,d4
        and.w   #$000f,d4
        lsl.w   #8,d4
        move.w  d2,d0
        and.w   #$000f,d0
        lsl.w   #4,d0
        or.w    d0,d4
        move.w  d3,d0
        and.w   #$000f,d0
        or.w    d0,d4
        move.w  d4,2(a2)
        addq.l  #4,a2
        dbf     d5,.lp
        movem.l (sp)+,d0-d5/a0-a2
        rts

wait_vbl:
        tst.b   swap_ready
        beq.s   .wv_w
        clr.b   swap_ready
        bsr.s   swap_buffers
.wv_w:
        move.w  INTREQR+CUSTOM,d0
        btst    #5,d0                   ; INTB_VERTB (sprzetowe 50.02 Hz)
        beq.s   .wv_w
        move.w  #$0020,INTREQ+CUSTOM
        addq.l  #1,vbl_tick
        rts

swap_buffers:
        movem.l d0-d1/a0-a2,-(sp)
        lea     disp_bpl1(pc),a0
        lea     draw_bpl1(pc),a1
        lea     cop_bpls,a2
        moveq   #3,d0
.sw_lp: move.l  (a0),d1
        move.l  (a1),(a0)+
        move.l  d1,(a1)+
        move.w  d1,6(a2)
        swap    d1
        move.w  d1,2(a2)
        addq.l  #8,a2
        dbf     d0,.sw_lp
        movem.l (sp)+,d0-d1/a0-a2
        rts

; ----------------------------------------------------------------------------
; c2p_640x480_4bpl - Szybki C2P 640x480 4 bitplany (16 kolorow) z fast-path 0
; ----------------------------------------------------------------------------
c2p_640x480_4bpl:
        movem.l d0-d7/a0-a4,-(sp)
        lea     chunky_buf,a0
        move.l  draw_bpl1(pc),a1
        move.l  draw_bpl2(pc),a2
        move.l  draw_bpl3(pc),a3
        move.l  draw_bpl4(pc),a4
        move.w  #(BPL_SIZE)-1,d7        ; 38400 bajtow na bitplan (po 8 px naraz!)

        cnop    0,4
.c2p_lp:
        move.l  (a0)+,d0                ; p0 p1 p2 p3
        move.l  (a0)+,d1                ; p4 p5 p6 p7
        move.l  d0,d2
        or.l    d1,d2
        bne.s   .c2p_nz
        clr.b   (a1)+
        clr.b   (a2)+
        clr.b   (a3)+
        clr.b   (a4)+
        dbf     d7,.c2p_lp
        movem.l (sp)+,d0-d7/a0-a4
        rts

.c2p_nz:
        ; Konwersja 8 pikseli (p0..p7, bity 0..3) do 4 bajtow (d3=b0, d4=b1, d5=b2, d6=b3)
        moveq   #0,d3
        moveq   #0,d4
        moveq   #0,d5
        moveq   #0,d6

        ; p0..p3 (d0 od gory: p0 w bitach 24..31 -> bit 7)
        rol.l   #8,d0
        btst    #0,d0
        beq.s   .b7_1
        bset    #7,d3
.b7_1:  btst    #1,d0
        beq.s   .b7_2
        bset    #7,d4
.b7_2:  btst    #2,d0
        beq.s   .b7_3
        bset    #7,d5
.b7_3:  btst    #3,d0
        beq.s   .b7_4
        bset    #7,d6
.b7_4:
        rol.l   #8,d0
        btst    #0,d0
        beq.s   .b6_1
        bset    #6,d3
.b6_1:  btst    #1,d0
        beq.s   .b6_2
        bset    #6,d4
.b6_2:  btst    #2,d0
        beq.s   .b6_3
        bset    #6,d5
.b6_3:  btst    #3,d0
        beq.s   .b6_4
        bset    #6,d6
.b6_4:
        rol.l   #8,d0
        btst    #0,d0
        beq.s   .b5_1
        bset    #5,d3
.b5_1:  btst    #1,d0
        beq.s   .b5_2
        bset    #5,d4
.b5_2:  btst    #2,d0
        beq.s   .b5_3
        bset    #5,d5
.b5_3:  btst    #3,d0
        beq.s   .b5_4
        bset    #5,d6
.b5_4:
        rol.l   #8,d0
        btst    #0,d0
        beq.s   .b4_1
        bset    #4,d3
.b4_1:  btst    #1,d0
        beq.s   .b4_2
        bset    #4,d4
.b4_2:  btst    #2,d0
        beq.s   .b4_3
        bset    #4,d5
.b4_3:  btst    #3,d0
        beq.s   .b4_4
        bset    #4,d6
.b4_4:
        ; p4..p7 (d1)
        rol.l   #8,d1
        btst    #0,d1
        beq.s   .b3_1
        bset    #3,d3
.b3_1:  btst    #1,d1
        beq.s   .b3_2
        bset    #3,d4
.b3_2:  btst    #2,d1
        beq.s   .b3_3
        bset    #3,d5
.b3_3:  btst    #3,d1
        beq.s   .b3_4
        bset    #3,d6
.b3_4:
        rol.l   #8,d1
        btst    #0,d1
        beq.s   .b2_1
        bset    #2,d3
.b2_1:  btst    #1,d1
        beq.s   .b2_2
        bset    #2,d4
.b2_2:  btst    #2,d1
        beq.s   .b2_3
        bset    #2,d5
.b2_3:  btst    #3,d1
        beq.s   .b2_4
        bset    #2,d6
.b2_4:
        rol.l   #8,d1
        btst    #0,d1
        beq.s   .b1_1
        bset    #1,d3
.b1_1:  btst    #1,d1
        beq.s   .b1_2
        bset    #1,d4
.b1_2:  btst    #2,d1
        beq.s   .b1_3
        bset    #1,d5
.b1_3:  btst    #3,d1
        beq.s   .b1_4
        bset    #1,d6
.b1_4:
        rol.l   #8,d1
        btst    #0,d1
        beq.s   .b0_1
        bset    #0,d3
.b0_1:  btst    #1,d1
        beq.s   .b0_2
        bset    #0,d4
.b0_2:  btst    #2,d1
        beq.s   .b0_3
        bset    #0,d5
.b0_3:  btst    #3,d1
        beq.s   .b0_4
        bset    #0,d6
.b0_4:

        move.b  d3,(a1)+
        move.b  d4,(a2)+
        move.b  d5,(a3)+
        move.b  d6,(a4)+
        dbf     d7,.c2p_lp

        movem.l (sp)+,d0-d7/a0-a4
        rts

        cnop    0,4
vbl_tick:      dc.l 0
gfx_base:      dc.l 0
old_acti_view: dc.l 0
swap_ready:    dc.b 0,0
gfx_name:      dc.b "graphics.library",0
        even

        section chip_cop,data_c
        cnop    0,8
copper_list:
        dc.w    $01fc,$0003             ; FMODE: 64-bit fetch AGA
        dc.w    $0100,$4241             ; BPLCON0: 4 bitplany (16 kol.), COLOR, SHRES, ECSENA=1 (NO LACE!)
        dc.w    $0102,$0000             ; BPLCON1
        dc.w    $0104,$0024             ; BPLCON2
        dc.w    $0106,$0c01             ; BPLCON3: EXTBLKEN=1, bank 0, LOCT=0
        dc.w    $008e,$8c41             ; DIWSTRT (v=$8c=140, h=$41)
        dc.w    $0090,$6ce1             ; DIWSTOP (v=$26c=620 -> 480 linii!)
        dc.w    $01e4,$1a18             ; DIWHIGH
        dc.w    $0092,$0018             ; DDFSTRT
        dc.w    $0094,$0060             ; DDFSTOP (80 B = 640 px)
        dc.w    $0108,$0000             ; BPL1MOD = 0 (progressive!)
        dc.w    $010a,$0000             ; BPL2MOD = 0 (progressive!)
cop_bpls:
        dc.w    $00e0,0,$00e2,0         ; BPL1
        dc.w    $00e4,0,$00e6,0         ; BPL2
        dc.w    $00e8,0,$00ea,0         ; BPL3
        dc.w    $00ec,0,$00ee,0         ; BPL4
        ; Paleta AGA 24-bit (16 kolorow: gorne + dolne nibble)
        dc.w    $0106,$0c01             ; LOCT=0 (gorne nibble)
cop_pal_hi:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0e01             ; LOCT=1 (dolne nibble)
cop_pal_lo:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0c01
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_buf_a: ds.b BPL_SIZE*4
bpl_buf_b: ds.b BPL_SIZE*4
        section code,code
