; ============================================================================
; gfx_astral_4bpl.i - Bare-Metal AGA 640x480 PAL HIRES LACE + LOF (4 bpl/16k)
; Dokladnie ten sam sprawdzony tryb co Astral Frontier: Solaris AGA v2.0.9!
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

        move.w  #$01e0,CUSTOM+DMACON
        move.w  #$0020,CUSTOM+DMACON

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
        moveq   #0,d1
        bsr.w   set_cop_planes_off

        lea     CUSTOM,a5
        move.w  #$0020,$01dc(a5)        ; BEAMCON0: PAL
        move.w  #$0180,$009c(a5)
        move.l  #copper_list,$0080(a5)
        move.w  #$83c0,$0096(a5)        ; DMAEN | BPLEN | COPEN
        clr.w   $0088(a5)
        clr.w   $0110(a5)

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
        move.w  #$000f,CUSTOM+DMACON
        move.l  gfx_base(pc),d0
        beq.s   .sr_dn
        move.l  d0,a6
        move.l  38(a6),CUSTOM+$080
        clr.w   CUSTOM+$088
        move.l  old_acti_view(pc),a1
        jsr     -222(a6)
        jsr     -270(a6)
        jsr     -228(a6)
        jsr     -462(a6)
        move.l  gfx_base(pc),a1
        move.l  4.w,a6
        jsr     -414(a6)
        clr.l   gfx_base
.sr_dn:
        movem.l (sp)+,d0-d7/a0-a6
        rts

; a0 = 16 kolorow 24-bit ($00RRGGBB)
load_fluke_pal16:
        movem.l d0-d5/a0-a2,-(sp)
        lea     cop_pal_hi,a1
        lea     cop_pal_lo,a2
        moveq   #15,d5
.lp:    move.l  (a0)+,d0
        move.w  d0,d3
        and.w   #$00ff,d3
        lsr.l   #8,d0
        move.w  d0,d2
        and.w   #$00ff,d2
        lsr.l   #8,d0
        move.w  d0,d1
        and.w   #$00ff,d1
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

; d1 = offset pola (0 lub 80)
set_cop_planes_off:
        movem.l d0/a0-a1,-(sp)
        lea     disp_bpl1(pc),a0
        lea     cop_bpls,a1
        moveq   #3,d0
.lp:    move.l  (a0)+,d2
        add.l   d1,d2
        move.w  d2,6(a1)
        swap    d2
        move.w  d2,2(a1)
        addq.l  #8,a1
        dbf     d0,.lp
        movem.l (sp)+,d0/a0-a1
        rts

wait_vbl:
        movem.l d0-d2/a0-a1,-(sp)
        tst.b   swap_ready
        beq.s   .wv_t
        clr.b   swap_ready
        lea     disp_bpl1(pc),a0
        lea     draw_bpl1(pc),a1
        moveq   #3,d0
.sw:    move.l  (a0),d1
        move.l  (a1),(a0)+
        move.l  d1,(a1)+
        dbf     d0,.sw
        moveq   #0,d1
        btst    #7,CUSTOM+$004
        bne.s   .wv_ev
        moveq   #80,d1
.wv_ev: bsr.s   set_cop_planes_off
.wv_t:
.w_v0:  move.l  CUSTOM+$004,d0
        and.l   #$0001ff00,d0
        cmp.l   #$00002000,d0
        blo.s   .w_v0
.w_v1:  move.l  CUSTOM+$004,d0
        and.l   #$0001ff00,d0
        cmp.l   #$00002000,d0
        bhs.s   .w_v1
        addq.l  #1,vbl_tick
        movem.l (sp)+,d0-d2/a0-a1
        rts

vbl_lof_server:
        movem.l d0-d2,-(sp)
        addq.l  #1,hw_vbl_cnt
        move.l  disp_bpl1(pc),d0
        beq.s   .vl_dn
        moveq   #0,d1
        btst    #7,CUSTOM+$004
        bne.s   .vl_ev
        moveq   #80,d1
.vl_ev: bsr.w   set_cop_planes_off
.vl_dn: movem.l (sp)+,d0-d2
        moveq   #0,d0
        rts

c2p_640x480_4bpl:
        movem.l d0-d7/a0-a4,-(sp)
        lea     chunky_buf,a0
        move.l  draw_bpl1(pc),a1
        move.l  draw_bpl2(pc),a2
        move.l  draw_bpl3(pc),a3
        move.l  draw_bpl4(pc),a4
        move.w  #(BPL_SIZE)-1,d7
        cnop    0,4
.c2p_lp:
        move.l  (a0)+,d0
        move.l  (a0)+,d1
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
        moveq   #0,d3
        moveq   #0,d4
        moveq   #0,d5
        moveq   #0,d6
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
.b7_4:  rol.l   #8,d0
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
.b6_4:  rol.l   #8,d0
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
.b5_4:  rol.l   #8,d0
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
.b4_4:  rol.l   #8,d1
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
.b3_4:  rol.l   #8,d1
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
.b2_4:  rol.l   #8,d1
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
.b1_4:  rol.l   #8,d1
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
.b0_4:  move.b  d3,(a1)+
        move.b  d4,(a2)+
        move.b  d5,(a3)+
        move.b  d6,(a4)+
        dbf     d7,.c2p_lp
        movem.l (sp)+,d0-d7/a0-a4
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
vbl_srv_name:  dc.b "Fluke640_LOF_50Hz",0
        even

        section chip_cop,data_c
        cnop    0,8
copper_list:
        dc.w    $0100,$c205             ; BPLCON0: 4 bpl (16 kol.), COLOR, HIRES, LACE, ECSENA=1
        dc.w    $0102,$0000
        dc.w    $0104,$0024
        dc.w    $0106,$0000
        dc.w    $01fc,$0003             ; FMODE: 64-bit fetch AGA
        dc.w    $008e,$2c81             ; DIWSTRT
        dc.w    $0090,$1cc1             ; DIWSTOP (480 linii)
        dc.w    $0092,$0038             ; DDFSTRT
        dc.w    $0094,$00c0             ; DDFSTOP
        dc.w    $0108,$0050             ; BPL1MOD = 80 (interlace)
        dc.w    $010a,$0050             ; BPL2MOD = 80
cop_bpls:
        dc.w    $00e0,0,$00e2,0
        dc.w    $00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0
        dc.w    $00ec,0,$00ee,0
        dc.w    $0106,$0000             ; LOCT=0 (gorne nibble)
cop_pal_hi:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0200             ; LOCT=1 (dolne nibble)
cop_pal_lo:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0000
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_buf_a: ds.b BPL_SIZE*4
bpl_buf_b: ds.b BPL_SIZE*4
        section code,code
