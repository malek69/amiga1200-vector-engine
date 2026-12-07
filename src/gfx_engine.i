; src/gfx_engine.i - Sprzet AGA 8 Bitplanow (256 kolorow, FMODE=3 64-bit DMA)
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
        move.w  #40959,d0
        moveq   #0,d1
.cl_ca: move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl_ca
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

aga_palette_24bit:
        dc.w $0001,$0482
        dc.w $0023,$090b
        dc.w $0023,$0b89
        dc.w $0035,$0d07
        dc.w $0036,$0f75
        dc.w $0137,$02f3
        dc.w $0148,$0471
        dc.w $0148,$06ef
        dc.w $0159,$086d
        dc.w $015a,$0aeb
        dc.w $016b,$0d59
        dc.w $016c,$0fd7
        dc.w $027d,$0155
        dc.w $027e,$03c3
        dc.w $028f,$0541
        dc.w $028f,$08cf
        dc.w $0200,$0de7
        dc.w $0310,$0b29
        dc.w $0410,$097b
        dc.w $0510,$07bd
        dc.w $0610,$05ff
        dc.w $0721,$0342
        dc.w $0821,$0184
        dc.w $0821,$0fd6
        dc.w $0931,$0d18
        dc.w $0a31,$0b5a
        dc.w $0b31,$09ad
        dc.w $0c31,$07ef
        dc.w $0d42,$0521
        dc.w $0e42,$0373
        dc.w $0f42,$01b5
        dc.w $0f52,$0f08
        dc.w $0021,$0a99
        dc.w $0032,$0e50
        dc.w $0142,$0128
        dc.w $0143,$04f0
        dc.w $0153,$07b7
        dc.w $0163,$0b8f
        dc.w $0174,$0e47
        dc.w $0284,$011e
        dc.w $0285,$05d6
        dc.w $0295,$08ae
        dc.w $02a6,$0b75
        dc.w $02b6,$0e3d
        dc.w $03c7,$0205
        dc.w $03c7,$05cc
        dc.w $03d8,$0894
        dc.w $03e8,$0c6c
        dc.w $0220,$0b5a
        dc.w $0330,$081e
        dc.w $0431,$05c1
        dc.w $0541,$0284
        dc.w $0551,$0f37
        dc.w $0651,$0cfb
        dc.w $0761,$09ae
        dc.w $0872,$0761
        dc.w $0982,$0415
        dc.w $0a82,$01d8
        dc.w $0a92,$0e8b
        dc.w $0ba2,$0b4e
        dc.w $0ca3,$08f2
        dc.w $0db3,$05b5
        dc.w $0ec3,$0268
        dc.w $0fd3,$002c
        dc.w $0212,$000d
        dc.w $0213,$0a5b
        dc.w $0314,$04a9
        dc.w $0315,$0de7
        dc.w $0426,$0735
        dc.w $0527,$0183
        dc.w $0528,$0bd1
        dc.w $0638,$052f
        dc.w $0639,$0f7d
        dc.w $073a,$08cb
        dc.w $084b,$0219
        dc.w $084c,$0c67
        dc.w $094d,$06b5
        dc.w $0a5e,$0003
        dc.w $0a5f,$0a51
        dc.w $0b5f,$04af
        dc.w $0222,$0035
        dc.w $0223,$0ad1
        dc.w $0333,$048c
        dc.w $0344,$0d38
        dc.w $0445,$07d3
        dc.w $0555,$018f
        dc.w $0566,$0b3a
        dc.w $0667,$05d6
        dc.w $0678,$0f81
        dc.w $0788,$083d
        dc.w $0889,$02d8
        dc.w $089a,$0c84
        dc.w $09aa,$063f
        dc.w $0aab,$00db
        dc.w $0abc,$0a86
        dc.w $0bcd,$0432
        dc.w $0012,$079d
        dc.w $0023,$090b
        dc.w $0023,$0b89
        dc.w $0035,$0d07
        dc.w $0036,$0f75
        dc.w $0137,$02f3
        dc.w $0148,$0471
        dc.w $0148,$06ef
        dc.w $0159,$086d
        dc.w $015a,$0aeb
        dc.w $016b,$0d59
        dc.w $016c,$0fd7
        dc.w $027d,$0155
        dc.w $027e,$03c3
        dc.w $028f,$0541
        dc.w $028f,$08cf
        dc.w $0200,$0de7
        dc.w $0310,$0b29
        dc.w $0410,$097b
        dc.w $0510,$07bd
        dc.w $0610,$05ff
        dc.w $0721,$0342
        dc.w $0821,$0184
        dc.w $0821,$0fd6
        dc.w $0931,$0d18
        dc.w $0a31,$0b5a
        dc.w $0b31,$09ad
        dc.w $0c31,$07ef
        dc.w $0d42,$0521
        dc.w $0e42,$0373
        dc.w $0f42,$01b5
        dc.w $0f52,$0f08
        dc.w $0021,$0a99
        dc.w $0032,$0e50
        dc.w $0142,$0128
        dc.w $0143,$04f0
        dc.w $0153,$07b7
        dc.w $0163,$0b8f
        dc.w $0174,$0e47
        dc.w $0284,$011e
        dc.w $0285,$05d6
        dc.w $0295,$08ae
        dc.w $02a6,$0b75
        dc.w $02b6,$0e3d
        dc.w $03c7,$0205
        dc.w $03c7,$05cc
        dc.w $03d8,$0894
        dc.w $03e8,$0c6c
        dc.w $0220,$0b5a
        dc.w $0330,$081e
        dc.w $0431,$05c1
        dc.w $0541,$0284
        dc.w $0551,$0f37
        dc.w $0651,$0cfb
        dc.w $0761,$09ae
        dc.w $0872,$0761
        dc.w $0982,$0415
        dc.w $0a82,$01d8
        dc.w $0a92,$0e8b
        dc.w $0ba2,$0b4e
        dc.w $0ca3,$08f2
        dc.w $0db3,$05b5
        dc.w $0ec3,$0268
        dc.w $0fd3,$002c
        dc.w $0212,$000d
        dc.w $0213,$0a5b
        dc.w $0314,$04a9
        dc.w $0315,$0de7
        dc.w $0426,$0735
        dc.w $0527,$0183
        dc.w $0528,$0bd1
        dc.w $0638,$052f
        dc.w $0639,$0f7d
        dc.w $073a,$08cb
        dc.w $084b,$0219
        dc.w $084c,$0c67
        dc.w $094d,$06b5
        dc.w $0a5e,$0003
        dc.w $0a5f,$0a51
        dc.w $0b5f,$04af
        dc.w $0222,$0035
        dc.w $0223,$0ad1
        dc.w $0333,$048c
        dc.w $0344,$0d38
        dc.w $0445,$07d3
        dc.w $0555,$018f
        dc.w $0566,$0b3a
        dc.w $0667,$05d6
        dc.w $0678,$0f81
        dc.w $0788,$083d
        dc.w $0889,$02d8
        dc.w $089a,$0c84
        dc.w $09aa,$063f
        dc.w $0aab,$00db
        dc.w $0abc,$0a86
        dc.w $0bcd,$0432
        dc.w $0012,$079d
        dc.w $0023,$090b
        dc.w $0023,$0b89
        dc.w $0035,$0d07
        dc.w $0036,$0f75
        dc.w $0137,$02f3
        dc.w $0148,$0471
        dc.w $0148,$06ef
        dc.w $0159,$086d
        dc.w $015a,$0aeb
        dc.w $016b,$0d59
        dc.w $016c,$0fd7
        dc.w $027d,$0155
        dc.w $027e,$03c3
        dc.w $028f,$0541
        dc.w $028f,$08cf
        dc.w $0200,$0de7
        dc.w $0310,$0b29
        dc.w $0410,$097b
        dc.w $0510,$07bd
        dc.w $0610,$05ff
        dc.w $0721,$0342
        dc.w $0821,$0184
        dc.w $0821,$0fd6
        dc.w $0931,$0d18
        dc.w $0a31,$0b5a
        dc.w $0b31,$09ad
        dc.w $0c31,$07ef
        dc.w $0d42,$0521
        dc.w $0e42,$0373
        dc.w $0f42,$01b5
        dc.w $0f52,$0f08
        dc.w $0021,$0a99
        dc.w $0032,$0e50
        dc.w $0142,$0128
        dc.w $0143,$04f0
        dc.w $0153,$07b7
        dc.w $0163,$0b8f
        dc.w $0174,$0e47
        dc.w $0284,$011e
        dc.w $0285,$05d6
        dc.w $0295,$08ae
        dc.w $02a6,$0b75
        dc.w $02b6,$0e3d
        dc.w $03c7,$0205
        dc.w $03c7,$05cc
        dc.w $03d8,$0894
        dc.w $03e8,$0c6c
        dc.w $0220,$0b5a
        dc.w $0330,$081e
        dc.w $0431,$05c1
        dc.w $0541,$0284
        dc.w $0551,$0f37
        dc.w $0651,$0cfb
        dc.w $0761,$09ae
        dc.w $0872,$0761
        dc.w $0982,$0415
        dc.w $0a82,$01d8
        dc.w $0a92,$0e8b
        dc.w $0ba2,$0b4e
        dc.w $0ca3,$08f2
        dc.w $0db3,$05b5
        dc.w $0ec3,$0268
        dc.w $0fd3,$002c

        section cop_chip,data_c
        even
copper_list:
        dc.w    $0106,$0c00,$01fc,$0003
        dc.w    $008e,$2c81,$0090,$2cc1
cop_ddf:
        dc.w    $0092,$0038,$0094,$00b8
        dc.w    $0108,$0000,$010a,$0000
        dc.w    $0102,$0000,$0104,$0000
cop_bpl_ptrs:
        dc.w    $00e0,0,$00e2,0,$00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0,$00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0,$00f4,0,$00f6,0
        dc.w    $00f8,0,$00fa,0,$00fc,0,$00fe,0
cop_bplcon0:
        dc.w    $0100,$0210
        ; --- Wielobarwny raster Coppera (0% obciazenia CPU) ---
        dc.w    $2c07,$fffe,$0180,$0013 ; gorny pasek HUD (granat)
        dc.w    $4107,$fffe,$0180,$0048 ; jasna linia ramki HUD
        dc.w    $4207,$fffe,$0180,$0001 ; gleboka przestrzen kosmiczna
        dc.w    $9007,$fffe,$0180,$0002 ; subtelny horyzont (poswiata 1)
        dc.w    $a807,$fffe,$0180,$0103 ; subtelny horyzont (poswiata 2)
        dc.w    $c007,$fffe,$0180,$0002 ; powrot do glebi
        dc.w    $d807,$fffe,$0180,$0001
        dc.w    $ffdf,$fffe             ; przekroczenie linii 255 PAL
        dc.w    $0207,$fffe,$0180,$0048 ; dolna linia ramki odprawy
        dc.w    $0307,$fffe,$0180,$0013 ; dolny panel komend HUD
        dc.w    $2b07,$fffe,$0180,$0000 ; czarna ramka poza ekranem
        dc.w    $ffff,$fffe

        section bpl_chip,bss_c
        even
bpl_buf_a:  ds.b 163840+32
bpl_buf_b:  ds.b 163840+32
        section code,code


; set_aga_hires_mode: d0.b = 0 -> 320x256 (50 FPS), d0.b = 1 -> 640x256 Hi-Res (25/50 FPS)
set_aga_hires_mode:
        tst.b   d0
        bne.s   .hi640
        move.w  #$0038,cop_ddf+2
        move.w  #$00b8,cop_ddf+6
        move.w  #$0210,cop_bplcon0+2
        clr.b   vec_hires_mode
        rts
.hi640: move.w  #$003c,cop_ddf+2
        move.w  #$00c4,cop_ddf+6
        move.w  #$8210,cop_bplcon0+2
        move.b  #1,vec_hires_mode
        rts


; vec_auto_select_res: automatycznie wybiera 640x256 Hi-Res dla 68040/060 lub 320x256 dla 68020/030
vec_auto_select_res:
        movem.l d0/a6,-(sp)
        move.l  4.w,a6
        move.w  296(a6),d0              ; ExecBase->AttnFlags
        btst    #3,d0                   ; AFB_68040
        bne.s   .use_hi
        btst    #7,d0                   ; AFB_68060
        bne.s   .use_hi
        moveq   #0,d0
        bsr.w   set_aga_hires_mode
        bra.s   .asr_dn
.use_hi:moveq   #1,d0
        bsr.w   set_aga_hires_mode
.asr_dn:movem.l (sp)+,d0/a6
        rts

; vec_set_fade_level: skaluje jasnosc 256-kolorowej palety AGA (d0.w = 0..256)
vec_set_fade_level:
        movem.l d0-d7/a0-a1,-(sp)
        move.w  d0,d6
        lea     aga_pal256,a0
        lea     aga_palette_24bit,a1
        move.w  #255,d7
.fd_lp: move.l  (a0)+,d0
        ; R
        move.l  d0,d1
        swap    d1
        and.w   #$ff,d1
        mulu.w  d6,d1
        lsr.w   #8,d1
        swap    d1
        clr.w   d1
        ; G
        move.w  d0,d2
        lsr.w   #8,d2
        and.w   #$ff,d2
        mulu.w  d6,d2
        lsr.w   #8,d2
        lsl.w   #8,d2
        ; B
        move.w  d0,d3
        and.w   #$ff,d3
        mulu.w  d6,d3
        lsr.w   #8,d3
        or.w    d2,d3
        move.w  d3,d1
        move.l  d1,(a1)+
        dbf     d7,.fd_lp
        bsr.w   load_aga_palette_256
        movem.l (sp)+,d0-d7/a0-a1
        rts

wait_blitter:
        lea     CUSTOM,a5
        btst    #6,$002(a5)
.wb:    btst    #6,$002(a5)
        bne.s   .wb
        rts
