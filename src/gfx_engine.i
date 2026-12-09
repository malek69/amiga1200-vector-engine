; src/gfx_engine.i - Prawidlowe otwarcie 640x480 NON-INTERLACED AGA przez graphics.library (SetChipRev + OpenScreenTagList)
CUSTOM      equ $dff000
INTENA      equ $09a
INTREQR     equ $01e
INTREQ      equ $09c
DMACON      equ $096
CIAAPRA     equ $bfe001

sys_takeover:
        movem.l d1-d7/a0-a6,-(sp)
        move.l  4.w,a6

        lea     gfx_name(pc),a1
        moveq   #39,d0
        jsr     -552(a6)                ; OpenLibrary("graphics.library", 39)
        move.l  d0,gfx_base
        beq.w   .fail

        ; Odblokuj pelny chipset AGA w graphics.library (odpowiednik SetPatch dla grafiki!)
        move.l  d0,a6
        moveq   #15,d0                  ; SETCHIPREV_AA ($0000000f)
        jsr     -888(a6)                ; _LVOSetChipRev(SETCHIPREV_AA)

        move.l  4.w,a6
        lea     int_name(pc),a1
        moveq   #39,d0
        jsr     -552(a6)                ; OpenLibrary("intuition.library", 39)
        move.l  d0,int_base
        beq.w   .fail

        ; Otworz ekran 640x480 NON-INTERLACED (najpierw natywne VGA 640x480 $00039024, fallback $00008000)
        move.l  int_base(pc),a6
        sub.l   a0,a0
        lea     scr_tags(pc),a1
        jsr     -612(a6)                ; OpenScreenTagList(NULL, scr_tags)
        move.l  d0,scr_ptr
        bne.s   .scr_ok
        move.l  #$00008000,scr_disp_id
        sub.l   a0,a0
        lea     scr_tags(pc),a1
        jsr     -612(a6)
        move.l  d0,scr_ptr
        beq.w   .fail
        ; Wycentruj kadr 480 linii przez RasInfo->RyOffset = 112 + MakeScreen/RethinkDisplay
        move.l  scr_ptr(pc),a0
        lea     44(a0),a1               ; sc_ViewPort
        move.l  36(a1),a2               ; vp_RasInfo
        move.w  #112,10(a2)             ; ri_RyOffset = 112
        jsr     -378(a6)                ; _LVOMakeScreen(scr)
        jsr     -390(a6)                ; _LVORethinkDisplay()
.scr_ok:

        ; Alokuj 2 bufory ekranu (AllocScreenBuffer) dla 100% braku migotania!
        move.l  int_base(pc),a6
        move.l  scr_ptr(pc),a0
        sub.l   a1,a1
        moveq   #1,d0                   ; SB_SCREEN_BITMAP
        jsr     -768(a6)                ; _LVOAllocScreenBuffer
        move.l  d0,sb_buf0

        move.l  scr_ptr(pc),a0
        sub.l   a1,a1
        moveq   #0,d0
        jsr     -768(a6)                ; _LVOAllocScreenBuffer (ukryty drugi bufor)
        move.l  d0,sb_buf1

        move.l  d0,a0
        move.l  (a0),a2                 ; sb_BitMap
        lea     8(a2),a2                ; bm_Planes[0..7]
        lea     draw_bpl1(pc),a4
        moveq   #7,d1
.gp_lp: move.l  (a2)+,(a4)+
        dbf     d1,.gp_lp
        move.w  #1,cur_sb_idx

        ; Zaladuj 64-kolorowa palete 24-bit AGA przez LoadRGB32()
        move.l  scr_ptr(pc),a0
        lea     44(a0),a0               ; sc_ViewPort
        lea     rgb32_256_table,a1
        move.l  gfx_base(pc),a6
        jsr     -882(a6)                ; LoadRGB32(vp, rgb32_table)
        move.w  #$0020,$dff096          ; wylacz DMA sprajtow (ukrywa kursor myszy!)

        ; Zainstaluj sprzetowy serwer przerwania 50 Hz VBL (AddIntServer INTB_VERTB) dla muzyki .MOD
        move.l  4.w,a6
        moveq   #5,d0                   ; INTB_VERTB (50 Hz PAL)
        lea     vbl_int_node(pc),a1
        jsr     -168(a6)                ; _LVOAddIntServer
        move.b  #1,vbl_srv_on

        movem.l (sp)+,d1-d7/a0-a6
        moveq   #1,d0
        rts
.fail:  movem.l (sp)+,d1-d7/a0-a6
        moveq   #0,d0
        rts

sys_restore:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b   vbl_srv_on
        beq.s   .no_vs
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node(pc),a1
        jsr     -174(a6)                ; _LVORemIntServer
        clr.b   vbl_srv_on
.no_vs:
        move.w  #$8020,$dff096          ; przywroc DMA sprajtow
        move.l  int_base(pc),a6
        move.l  sb_buf1(pc),d0
        beq.s   .f_sb0
        move.l  scr_ptr(pc),a0
        move.l  d0,a1
        jsr     -774(a6)                ; _LVOFreeScreenBuffer
.f_sb0: move.l  sb_buf0(pc),d0
        beq.s   .f_sc
        move.l  scr_ptr(pc),a0
        move.l  d0,a1
        jsr     -774(a6)
.f_sc:  move.l  scr_ptr(pc),d0
        beq.s   .no_sc
        move.l  d0,a0
        move.l  int_base(pc),a6
        jsr     -66(a6)                 ; CloseScreen(scr_ptr)
        clr.l   scr_ptr
.no_sc: move.l  gfx_base(pc),d0
        beq.s   .no_gf
        move.l  d0,a1
        move.l  4.w,a6
        jsr     -414(a6)
        clr.l   gfx_base
.no_gf: move.l  int_base(pc),d0
        beq.s   .no_in
        move.l  d0,a1
        move.l  4.w,a6
        jsr     -414(a6)
        clr.l   int_base
.no_in: movem.l (sp)+,d0-d7/a0-a6
        rts

wait_vbl:
        movem.l d0-d1/a0-a2/a6,-(sp)
        tst.b   swap_ready
        beq.s   .wv_t
        clr.b   swap_ready
        move.l  sb_buf0(pc),a1
        tst.w   cur_sb_idx
        beq.s   .sb_ok
        move.l  sb_buf1(pc),a1
.sb_ok: move.l  scr_ptr(pc),a0
        move.l  int_base(pc),a6
        jsr     -780(a6)                ; _LVOChangeScreenBuffer(scr, sb)
        eor.w   #1,cur_sb_idx
        move.l  sb_buf0(pc),a0
        tst.w   cur_sb_idx
        beq.s   .dr_ok
        move.l  sb_buf1(pc),a0
.dr_ok: move.l  (a0),a2
        lea     8(a2),a2
        lea     draw_bpl1(pc),a4
        moveq   #7,d1
.sw_p:  move.l  (a2)+,(a4)+
        dbf     d1,.sw_p
.wv_t:  move.l  gfx_base(pc),a6
        jsr     -270(a6)                ; _LVOWaitTOF()
        addq.l  #1,vbl_tick
        movem.l (sp)+,d0-d1/a0-a2/a6
        rts

swap_buffers:
        rts

        even
vbl_tick:   dc.l 0
vbr_base:   dc.l 0
swap_ready: dc.b 0,0
int_base:   dc.l 0
gfx_base:   dc.l 0
scr_ptr:    dc.l 0
sb_buf0:    dc.l 0
sb_buf1:    dc.l 0
cur_sb_idx: dc.w 0
int_name:   dc.b "intuition.library",0
gfx_name:   dc.b "graphics.library",0
        even

scr_tags:
        dc.l    $80000023,640           ; SA_Width = 640
        dc.l    $80000024,480           ; SA_Height = 480
        dc.l    $80000025
scr_depth_val:
        dc.l    8                       ; SA_Depth = 8 (256 kolorow AGA!)
        dc.l    $8000002d,$000f         ; SA_Type = CUSTOMSCREEN
        dc.l    $80000032
scr_disp_id:
        dc.l    $00039024             ; SA_DisplayID = VGAPRODUCT_KEY (640x480 non-interlaced)
        dc.l    $80000038,1             ; SA_Quiet = TRUE
        dc.l    $80000039,1             ; SA_AutoScroll = TRUE
        dc.l    $8000003a,0             ; SA_Interleaved = FALSE
        dc.l    $8000003b,0             ; SA_Draggable = FALSE
        dc.l    $8000003c,1             ; SA_Exclusive = TRUE
        dc.l    0,0

rgb32_table:
        dc.w    64,0
        dc.l    $00000000,$02020202,$0a0a0a0a
        dc.l    $01010101,$04040404,$12121212
        dc.l    $02020202,$06060606,$1a1a1a1a
        dc.l    $03030303,$08080808,$24242424
        dc.l    $04040404,$0b0b0b0b,$2e2e2e2e
        dc.l    $06060606,$0e0e0e0e,$38383838
        dc.l    $88888888,$aaaaaaaa,$dddddddd
        dc.l    $ffffffff,$ffffffff,$ffffffff
        dc.l    $08080808,$10101010,$1c1c1c1c
        dc.l    $0c0c0c0c,$16161616,$26262626
        dc.l    $10101010,$1e1e1e1e,$32323232
        dc.l    $15151515,$26262626,$3e3e3e3e
        dc.l    $1a1a1a1a,$2e2e2e2e,$4a4a4a4a
        dc.l    $20202020,$37373737,$57575757
        dc.l    $26262626,$40404040,$64646464
        dc.l    $2d2d2d2d,$4a4a4a4a,$72727272
        dc.l    $34343434,$54545454,$80808080
        dc.l    $3c3c3c3c,$5f5f5f5f,$8e8e8e8e
        dc.l    $44444444,$6a6a6a6a,$9c9c9c9c
        dc.l    $4d4d4d4d,$76767676,$aaaaaaaa
        dc.l    $56565656,$82828282,$b8b8b8b8
        dc.l    $60606060,$8e8e8e8e,$c6c6c6c6
        dc.l    $6a6a6a6a,$9b9b9b9b,$d4d4d4d4
        dc.l    $75757575,$a8a8a8a8,$e0e0e0e0
        dc.l    $80808080,$b4b4b4b4,$eaeaeaea
        dc.l    $8c8c8c8c,$c0c0c0c0,$f2f2f2f2
        dc.l    $98989898,$cccccccc,$f8f8f8f8
        dc.l    $a5a5a5a5,$d7d7d7d7,$fcfcfcfc
        dc.l    $b2b2b2b2,$e1e1e1e1,$ffffffff
        dc.l    $c0c0c0c0,$eaeaeaea,$ffffffff
        dc.l    $cececece,$f2f2f2f2,$ffffffff
        dc.l    $dcdcdcdc,$f8f8f8f8,$ffffffff
        dc.l    $e8e8e8e8,$fcfcfcfc,$ffffffff
        dc.l    $f2f2f2f2,$fefefefe,$ffffffff
        dc.l    $fafafafa,$ffffffff,$ffffffff
        dc.l    $ffffffff,$ffffffff,$ffffffff
        dc.l    $1a1a1a1a,$06060606,$02020202
        dc.l    $28282828,$0a0a0a0a,$04040404
        dc.l    $38383838,$10101010,$06060606
        dc.l    $48484848,$16161616,$08080808
        dc.l    $58585858,$1e1e1e1e,$0a0a0a0a
        dc.l    $6a6a6a6a,$27272727,$0d0d0d0d
        dc.l    $7c7c7c7c,$31313131,$10101010
        dc.l    $8e8e8e8e,$3c3c3c3c,$14141414
        dc.l    $a0a0a0a0,$48484848,$18181818
        dc.l    $b2b2b2b2,$55555555,$1c1c1c1c
        dc.l    $c2c2c2c2,$63636363,$20202020
        dc.l    $d0d0d0d0,$72727272,$26262626
        dc.l    $dc7c7c7c,$81818181,$2d2d2d2d
        dc.l    $e6e6e6e6,$91919191,$35353535
        dc.l    $eeeeeeee,$9f9f9f9f,$3f3f3f3f
        dc.l    $f4f4f4f4,$adadadad,$4b4b4b4b
        dc.l    $f8f8f8f8,$babababa,$58585858
        dc.l    $fcfcfcfc,$c6c6c6c6,$67676767
        dc.l    $fefefefe,$d1d1d1d1,$78787878
        dc.l    $ffffffff,$dcdcdcdc,$8b8b8b8b
        dc.l    $ffffffff,$e5e5e5e5,$9f9f9f9f
        dc.l    $ffffffff,$edededed,$b4b4b4b4
        dc.l    $ffffffff,$f4f4f4f4,$cacacaca
        dc.l    $ffffffff,$f9f9f9f9,$dededede
        dc.l    $ffffffff,$fcfcfcfc,$efefefef
        dc.l    $ffffffff,$fefefefe,$f7f7f7f7
        dc.l    $ffffffff,$ffffffff,$ffffffff
        dc.l    $ffffffff,$ffffffff,$ffffffff
        dc.l    0

wait_blitter:
        lea     CUSTOM,a5
        btst    #6,$002(a5)
.wb:    btst    #6,$002(a5)
        bne.s   .wb
        rts

vbl_music_server:
        movem.l d0-d7/a0-a6,-(sp)
        bsr.w   pt_music
        movem.l (sp)+,d0-d7/a0-a6
        moveq   #0,d0
        rts

        even
vbl_int_node:
        dc.l    0,0
        dc.b    2,0                     ; NT_INTERRUPT, pri 0
        dc.l    vbl_srv_name
        dc.l    0
        dc.l    vbl_music_server
vbl_srv_name:
        dc.b    "Vec3D_MOD_50Hz",0
vbl_srv_on:
        dc.b    0,0
        even
