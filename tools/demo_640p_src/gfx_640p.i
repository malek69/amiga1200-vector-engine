; ============================================================================
; gfx_640p.i - Bare-Metal HAL AGA 640x480 Non-Interlaced @ 50.02 Hz (~31.1kHz)
; ============================================================================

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

        ; Wyczysc oba bufory podwojnego buforowania w Chip RAM (4 x 38400 B)
        lea     bpl_buf_a,a0
        move.l  #(BPL_SIZE*4)/4-1,d0
.st_cl: clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .st_cl

        move.l  #bpl_buf_a,disp_bpl1
        move.l  #bpl_buf_a+BPL_SIZE,disp_bpl2
        move.l  #bpl_buf_b,draw_bpl1
        move.l  #bpl_buf_b+BPL_SIZE,draw_bpl2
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

wait_vbl:
        tst.b   swap_ready
        beq.s   .wv_w
        clr.b   swap_ready
        bsr.s   swap_buffers
.wv_w:
        bsr.w   poll_paula_dma
        move.w  INTREQR+CUSTOM,d0
        btst    #5,d0                   ; INTB_VERTB (sprzetowe 50.02 Hz)
        beq.s   .wv_w
        move.w  #$0020,INTREQ+CUSTOM
        addq.l  #1,vbl_tick
        rts

swap_buffers:
        move.l  disp_bpl1(pc),d0
        move.l  draw_bpl1(pc),disp_bpl1
        move.l  d0,draw_bpl1
        move.l  disp_bpl1(pc),d1
        move.w  d1,cop_b1l
        swap    d1
        move.w  d1,cop_b1h

        move.l  disp_bpl2(pc),d0
        move.l  draw_bpl2(pc),disp_bpl2
        move.l  d0,draw_bpl2
        move.l  disp_bpl2(pc),d1
        move.w  d1,cop_b2l
        swap    d1
        move.w  d1,cop_b2h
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
        dc.w    $0100,$2241             ; BPLCON0: 2 bitplany, COLOR, SHRES, ECSENA=1 (NO LACE!)
        dc.w    $0102,$0000             ; BPLCON1
        dc.w    $0104,$0024             ; BPLCON2
        dc.w    $0106,$0c01             ; BPLCON3: EXTBLKEN=1
        dc.w    $008e,$8c41             ; DIWSTRT (v=$8c=140, h=$41)
        dc.w    $0090,$6ce1             ; DIWSTOP (v=$26c=620 -> 480 linii!)
        dc.w    $01e4,$1a18             ; DIWHIGH
        dc.w    $0092,$0018             ; DDFSTRT
        dc.w    $0094,$0060             ; DDFSTOP (80 B = 640 px)
        dc.w    $0108,$0000             ; BPL1MOD = 0 (progressive!)
        dc.w    $010a,$0000             ; BPL2MOD = 0 (progressive!)
cop_c0: dc.w    $0180,$0eee             ; kolor 0: jasne tlo
cop_c1: dc.w    $0182,$0111             ; kolor 1: czern (bpl1)
cop_c2: dc.w    $0184,$0e11             ; kolor 2: czerwien (bpl2)
cop_c3: dc.w    $0186,$0e11             ; kolor 3: czerwien (bpl1+bpl2)
        dc.w    $00e0
cop_b1h: dc.w   0
        dc.w    $00e2
cop_b1l: dc.w   0
        dc.w    $00e4
cop_b2h: dc.w   0
        dc.w    $00e6
cop_b2l: dc.w   0
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_buf_a: ds.b BPL_SIZE*2
bpl_buf_b: ds.b BPL_SIZE*2
