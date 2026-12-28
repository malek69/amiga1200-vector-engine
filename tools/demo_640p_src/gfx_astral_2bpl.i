; ============================================================================
; gfx_astral_2bpl.i - Bare-Metal AGA 640x480 PAL HIRES LACE + LOF (2 bpl)
; Dokladnie ten sam sprawdzony tryb co Astral Frontier: Solaris AGA v2.0.9!
;   BEAMCON0 = $0020 (PAL), FMODE = $0003, DIWSTRT = $2c81, DIWSTOP = $1cc1
;   DDFSTRT = $0038, DDFSTOP = $00c0, BPL1MOD = BPL2MOD = $0050
;   BPLCON0 = $a205 (2 bpl, COLOR, HIRES, LACE, ECSENA=1) + LOF w VBL IRQ
; ============================================================================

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

        ; Wylacz DMA grafiki na czas budowy buforow
        move.w  #$01e0,CUSTOM+DMACON
        move.w  #$0020,CUSTOM+DMACON

        ; Wyczysc oba bufory bitplanow (4 x 38400 B = 153600 B)
        lea     bpl_buf_a,a0
        move.l  #(BPL_SIZE*4)/4-1,d0
.st_cl: clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .st_cl

        move.l  #bpl_buf_a,disp_bpl1
        move.l  #bpl_buf_a+BPL_SIZE,disp_bpl2
        move.l  #bpl_buf_b,draw_bpl1
        move.l  #bpl_buf_b+BPL_SIZE,draw_bpl2
        moveq   #0,d1
        bsr.w   set_cop_planes_off

        ; Dokladnie jak w Astral Frontier v2.0.9: czysty PAL + LOF
        lea     CUSTOM,a5
        move.w  #$0020,$01dc(a5)        ; BEAMCON0: PAL
        move.w  #$0180,$009c(a5)        ; wyczysc zalegle flagi
        move.l  #copper_list,$0080(a5)
        move.w  #$83c0,$0096(a5)        ; DMAEN | BPLEN | COPEN
        clr.w   $0088(a5)               ; COPJMP1
        clr.w   $0110(a5)               ; reset BPL1DAT

        ; Uruchom 50 Hz VBL server do przelaczania pol interlace (LOF)
        move.l  4.w,a6
        moveq   #5,d0                   ; INTB_VERTB
        lea     vbl_int_node,a1
        jsr     -168(a6)                ; AddIntServer()
        move.b  #1,vbl_srv_on

        movem.l (sp)+,d1-d7/a0-a6
        moveq   #1,d0
        rts

.st_fail:
        movem.l (sp)+,d1-d7/a0-a6
        moveq   #0,d0
        rts

sys_restore:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b   vbl_srv_on
        beq.s   .no_vs
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node,a1
        jsr     -174(a6)                ; RemIntServer()
        clr.b   vbl_srv_on
.no_vs:
        move.w  #$000f,CUSTOM+DMACON    ; wylacz audio DMA
        move.l  gfx_base(pc),d0
        beq.s   .sr_dn
        move.l  d0,a6
        move.l  38(a6),CUSTOM+$080      ; gb_copinit
        clr.w   CUSTOM+$088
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

; d1 = offset pola (0 = parzyste, 80 = nieparzyste)
set_cop_planes_off:
        move.l  disp_bpl1(pc),d0
        add.l   d1,d0
        move.w  d0,cop_b1l
        swap    d0
        move.w  d0,cop_b1h
        move.l  disp_bpl2(pc),d0
        add.l   d1,d0
        move.w  d0,cop_b2l
        swap    d0
        move.w  d0,cop_b2h
        rts

; Sprzetowe czekanie na nowy VBL w VPOSR (identycznie jak w Astral Frontier v2.0.9!)
wait_vbl:
        movem.l d0-d1/a0-a2,-(sp)
        tst.b   swap_ready
        beq.s   .wv_t
        clr.b   swap_ready
        move.l  disp_bpl1(pc),d0
        move.l  draw_bpl1(pc),disp_bpl1
        move.l  d0,draw_bpl1
        move.l  disp_bpl2(pc),d0
        move.l  draw_bpl2(pc),disp_bpl2
        move.l  d0,draw_bpl2
        moveq   #0,d1
        btst    #7,CUSTOM+$004
        bne.s   .wv_ev
        moveq   #80,d1
.wv_ev: bsr.s   set_cop_planes_off
.wv_t:
        bsr.w   poll_paula_dma
.w_v0:  move.l  CUSTOM+$004,d0
        and.l   #$0001ff00,d0
        cmp.l   #$00002000,d0
        blo.s   .w_v0
.w_v1:  move.l  CUSTOM+$004,d0
        and.l   #$0001ff00,d0
        cmp.l   #$00002000,d0
        bhs.s   .w_v1
        addq.l  #1,vbl_tick
        bsr.w   poll_paula_dma
        movem.l (sp)+,d0-d1/a0-a2
        rts

vbl_lof_server:
        movem.l d0-d1,-(sp)
        addq.l  #1,hw_vbl_cnt
        move.l  disp_bpl1(pc),d0
        beq.s   .vl_dn
        moveq   #0,d1
        btst    #7,CUSTOM+$004          ; VPOSR bit 15 = LOF
        bne.s   .vl_ev
        moveq   #80,d1
.vl_ev: bsr.w   set_cop_planes_off
.vl_dn: movem.l (sp)+,d0-d1
        moveq   #0,d0
        rts

        cnop    0,4
vbl_tick:      dc.l 0
hw_vbl_cnt:    dc.l 0
gfx_base:      dc.l 0
old_acti_view: dc.l 0
swap_ready:    dc.b 0
vbl_srv_on:    dc.b 0
        cnop    0,4
vbl_int_node:
        dc.l    0,0
        dc.b    2,0
        dc.l    vbl_srv_name
        dc.l    0
        dc.l    vbl_lof_server
gfx_name:      dc.b "graphics.library",0
vbl_srv_name:  dc.b "Vec640_LOF_50Hz",0
        even

        section chip_cop,data_c
        cnop    0,8
copper_list:
        dc.w    $0100,$a205             ; BPLCON0: 2 bpl, COLOR, HIRES, LACE, ECSENA=1
        dc.w    $0102,$0000             ; BPLCON1
        dc.w    $0104,$0024             ; BPLCON2
        dc.w    $0106,$0000             ; BPLCON3: bank 0, LOCT=0
        dc.w    $01fc,$0003             ; FMODE: 64-bit fetch AGA
        dc.w    $008e,$2c81             ; DIWSTRT (640 px HIRES, VSTRT=$2c)
        dc.w    $0090,$1cc1             ; DIWSTOP (480 linii)
        dc.w    $0092,$0038             ; DDFSTRT (FMODE=3, 640 px)
        dc.w    $0094,$00c0             ; DDFSTOP (80 B / linia)
        dc.w    $0108,$0050             ; BPL1MOD = 80 (interlace)
        dc.w    $010a,$0050             ; BPL2MOD = 80
        dc.w    $0180
cop_c0: dc.w    $0eee                   ; kolor 0: jasne tlo
        dc.w    $0182
cop_c1: dc.w    $0111                   ; kolor 1: czern (bpl1)
        dc.w    $0184
cop_c2: dc.w    $0e11                   ; kolor 2: czerwien (bpl2)
        dc.w    $0186
cop_c3: dc.w    $0e11                   ; kolor 3: czerwien (bpl1+bpl2)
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
        section code,code
