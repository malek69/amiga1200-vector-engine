; ============================================================================
; raster_player_32c.s - Odtwarzacz R32L (320x200 @ 25 FPS, 32 kolory PLANAR)
; Tryb: czysty PAL LORES bez przeplotu (BEAMCON0=$0020, FMODE=$0003)
; Dekoder LZ4 pisze BEZPOSREDNIO do Chip RAM (5 x 8000 B = 40000 B), zero C2P!
; Audio: Paula DMA 14075 Hz signed 8-bit PCM (podwojny bufor 2x8192 B)
; Wywolanie: RASTER_PLAY DH0:hero   -> otwiera DH0:hero.r32 i DH0:hero.pcm
; ============================================================================

        machine 68020
        section code,code

CUSTOM         equ $dff000
INTREQR        equ $01e
INTREQ         equ $09c
DMACON         equ $096
CIAAPRA        equ $bfe001
AUD0LCH        equ $0a0
AUD0LEN        equ $0a4
AUD0PER        equ $0a6
AUD0VOL        equ $0a8
AUD1LCH        equ $0b0
AUD1LEN        equ $0b4
AUD1PER        equ $0b6
AUD1VOL        equ $0b8

AUDIO_BUF_SIZE equ 8192
AUDIO_PER      equ 252                  ; 14075 Hz
BPL_SZ         equ 8000                 ; 40 B x 200 linii
RAW_FRAME_SZ   equ 40000                ; 5 x 8000 B

start:
        move.l  a0,arg_ptr
        move.l  d0,arg_len
        movem.l d0-a6,-(sp)

        move.l  4.w,a6
        lea     dos_name(pc),a1
        moveq   #36,d0
        jsr     -552(a6)
        move.l  d0,dos_base
        beq.w   exit_only

        bsr.w   build_paths
        tst.l   d0
        beq.w   close_dos

        move.l  dos_base(pc),a6
        move.l  #path_r32,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_r32
        beq.w   close_dos

        move.l  fh_r32(pc),d1
        move.l  #r32_hdr,d2
        moveq   #16,d3
        jsr     -42(a6)
        cmp.l   #16,d0
        bne.w   close_r32
        cmp.l   #'R32L',r32_hdr
        bne.w   close_r32
        move.l  r32_hdr+4,frame_count

        move.l  #path_pcm,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_pcm

        bsr.w   sys_takeover
        tst.l   d0
        beq.w   close_pcm

        bsr.w   setup_paula_stream
        clr.l   hw_vbl_cnt
        clr.l   cur_fidx
        clr.b   exit_armed

mainloop:
        bsr.w   poll_paula_dma

        ; 25 FPS = hw_vbl_cnt / 2
        move.l  hw_vbl_cnt(pc),d7
        lsr.l   #1,d7
        cmp.l   frame_count(pc),d7
        bhs.w   shutdown

.catch: move.l  cur_fidx(pc),d0
        cmp.l   d7,d0
        bhi.s   .chk_exit
        bsr.w   read_and_show_frame
        tst.l   d0
        bmi.w   shutdown
        addq.l  #1,cur_fidx
        bra.s   .catch

.chk_exit:
        move.b  CIAAPRA,d0
        and.b   #$c0,d0
        cmp.b   #$c0,d0
        bne.s   .ce_nrel
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        beq.s   .ce_nrel
        move.b  #1,exit_armed
        bra.w   mainloop
.ce_nrel:
        tst.b   exit_armed
        beq.w   mainloop
        cmp.b   #$c0,d0
        bne.s   shutdown
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        bne.w   mainloop

shutdown:
        bsr.w   sys_restore
close_pcm:
        move.l  fh_pcm(pc),d1
        beq.s   close_r32
        move.l  dos_base(pc),a6
        jsr     -36(a6)
close_r32:
        move.l  fh_r32(pc),d1
        beq.s   close_dos
        move.l  dos_base(pc),a6
        jsr     -36(a6)
close_dos:
        move.l  dos_base(pc),a1
        move.l  4.w,a6
        jsr     -414(a6)
exit_only:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; ============================================================================
; read_and_show_frame -> czyta flag.l, opcjonalna palete 64B, blok LZ4 do draw_buf
; ============================================================================
read_and_show_frame:
        movem.l d1-d6/a0-a3/a6,-(sp)
        move.l  dos_base(pc),a6
        move.l  fh_r32(pc),d1
        move.l  #f_flag,d2
        moveq   #4,d3
        jsr     -42(a6)
        cmp.l   #4,d0
        bne.w   .rf_eof
        move.l  f_flag(pc),d4
        beq.w   .rf_same                ; 0 = identyczna klatka!

        ; Jesli bit 30: odczytaj 32 * uint16 BE RGB12 -> cop_pal
        btst    #30,d4
        beq.s   .no_pal
        move.l  fh_r32(pc),d1
        move.l  #pal_buf,d2
        moveq   #64,d3
        jsr     -42(a6)
        cmp.l   #64,d0
        bne.w   .rf_eof
.no_pal:
        move.l  d4,d3
        and.l   #$3fffffff,d3           ; comp_sz
        move.l  fh_r32(pc),d1
        move.l  #comp_buf,d2
        jsr     -42(a6)
        move.l  d4,d3
        and.l   #$3fffffff,d3
        cmp.l   d3,d0
        bne.w   .rf_eof

        move.l  draw_ptr(pc),a1
        btst    #31,d4
        beq.s   .do_lz4
        ; RAW copy (40000 B)
        lea     comp_buf,a0
        move.w  #(RAW_FRAME_SZ/4)-1,d0
.rcp:   move.l  (a0)+,(a1)+
        dbf     d0,.rcp
        bra.s   .swap
.do_lz4:
        lea     comp_buf,a0
        move.l  d3,d1
        bsr.w   lz4_decompress
.swap:
        ; Podmien bufory i ustaw nowa palete (jesli byla)
        move.l  disp_ptr(pc),d0
        move.l  draw_ptr(pc),disp_ptr
        move.l  d0,draw_ptr
        move.l  disp_ptr(pc),a0
        lea     cop_bpls,a1
        moveq   #4,d0
.sb:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        lea     BPL_SZ(a0),a0
        dbf     d0,.sb

        btst    #30,d4
        beq.s   .rf_same
        lea     pal_buf,a0
        lea     cop_pal,a1
        moveq   #31,d0
.sp:    move.w  (a0)+,2(a1)
        addq.l  #4,a1
        dbf     d0,.sp

.rf_same:
        movem.l (sp)+,d1-d6/a0-a3/a6
        moveq   #0,d0
        rts
.rf_eof:
        movem.l (sp)+,d1-d6/a0-a3/a6
        moveq   #-1,d0
        rts

; a0 = src, a1 = dst, d1 = comp_len
lz4_decompress:
        movem.l d0-d3/a0-a3,-(sp)
        lea     (a0,d1.l),a2
.tok:   cmp.l   a2,a0
        bhs.s   .dn
        moveq   #0,d0
        move.b  (a0)+,d0
        move.l  d0,d2
        lsr.w   #4,d2
        beq.s   .mat
        cmp.w   #15,d2
        bne.s   .lcp
.ll:    moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .ll
.lcp:   subq.l  #1,d2
.l1:    move.b  (a0)+,(a1)+
        subq.l  #1,d2
        bpl.s   .l1
.mat:   cmp.l   a2,a0
        bhs.s   .dn
        moveq   #0,d3
        move.b  (a0)+,d3
        moveq   #0,d2
        move.b  (a0)+,d2
        lsl.w   #8,d2
        or.w    d2,d3
        move.l  a1,a3
        sub.l   d3,a3
        moveq   #15,d2
        and.l   d0,d2
        cmp.w   #15,d2
        bne.s   .m4
.ml:    moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .ml
.m4:    addq.l  #3,d2
.m1:    move.b  (a3)+,(a1)+
        subq.l  #1,d2
        bpl.s   .m1
        bra.s   .tok
.dn:    movem.l (sp)+,d0-d3/a0-a3
        rts

; ============================================================================
; sys_takeover / sys_restore (czysty PAL LORES 320x200 5bpl, BEAMCON0=$0020)
; ============================================================================
sys_takeover:
        movem.l d1-d7/a0-a6,-(sp)
        move.l  4.w,a6
        lea     gfx_name(pc),a1
        moveq   #39,d0
        jsr     -552(a6)
        move.l  d0,gfx_base
        beq.w   .st_fail
        move.l  d0,a6
        move.l  34(a6),old_acti_view
        moveq   #15,d0
        jsr     -888(a6)
        sub.l   a1,a1
        jsr     -222(a6)
        jsr     -270(a6)
        jsr     -270(a6)
        jsr     -456(a6)
        jsr     -228(a6)
        move.w  #$01e0,CUSTOM+DMACON
        move.w  #$0020,CUSTOM+DMACON
        lea     bpl_buf_a,a0
        move.w  #(RAW_FRAME_SZ*2/4)-1,d0
.cl:    clr.l   (a0)+
        dbf     d0,.cl
        move.l  #bpl_buf_a,disp_ptr
        move.l  #bpl_buf_b,draw_ptr
        lea     bpl_buf_a,a0
        lea     cop_bpls,a1
        moveq   #4,d0
.sb:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        lea     BPL_SZ(a0),a0
        dbf     d0,.sb
        lea     CUSTOM,a5
        move.w  #$0020,$01dc(a5)        ; PAL
        move.w  #$0180,$009c(a5)
        move.l  #copper_list,$0080(a5)
        move.w  #$83c0,$0096(a5)
        clr.w   $0088(a5)
        clr.w   $0110(a5)
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node,a1
        jsr     -168(a6)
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
        beq.s   .nv
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node,a1
        jsr     -174(a6)
        clr.b   vbl_srv_on
.nv:    move.w  #$000f,CUSTOM+DMACON
        move.l  gfx_base(pc),d0
        beq.s   .sd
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
.sd:    movem.l (sp)+,d0-d7/a0-a6
        rts

vbl_server:
        addq.l  #1,hw_vbl_cnt
        moveq   #0,d0
        rts

; ============================================================================
; Paula DMA 14075 Hz double-buffer
; ============================================================================
setup_paula_stream:
        movem.l d0-d1/a0-a1/a5,-(sp)
        lea     aud_buf_0,a1
        bsr.w   read_pcm_chunk
        lea     aud_buf_1,a1
        bsr.w   read_pcm_chunk
        lea     CUSTOM,a5
        move.w  #$000f,DMACON(a5)
        move.w  #$0180,INTREQ(a5)
        move.l  #aud_buf_0,AUD0LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD0LEN(a5)
        move.w  #AUDIO_PER,AUD0PER(a5)
        move.w  #64,AUD0VOL(a5)
        move.l  #aud_buf_0,AUD1LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD1LEN(a5)
        move.w  #AUDIO_PER,AUD1PER(a5)
        move.w  #64,AUD1VOL(a5)
        move.w  #$8203,DMACON(a5)
        move.w  #1,pcm_buf_idx
        movem.l (sp)+,d0-d1/a0-a1/a5
        rts

poll_paula_dma:
        movem.l d0-d1/a0-a1/a5,-(sp)
        lea     CUSTOM,a5
        move.w  INTREQR(a5),d0
        btst    #7,d0
        beq.s   .ns
        move.w  #$0180,INTREQ(a5)
        move.w  pcm_buf_idx(pc),d0
        beq.s   .u0
        lea     aud_buf_1,a1
        clr.w   pcm_buf_idx
        bra.s   .go
.u0:    lea     aud_buf_0,a1
        move.w  #1,pcm_buf_idx
.go:    move.l  a1,AUD0LCH(a5)
        move.l  a1,AUD1LCH(a5)
        bsr.s   read_pcm_chunk
.ns:    movem.l (sp)+,d0-d1/a0-a1/a5
        rts

read_pcm_chunk:
        movem.l d0-d3/a0-a1/a6,-(sp)
        move.l  a1,a2
        move.l  fh_pcm(pc),d1
        beq.s   .rz
        move.l  a2,d2
        move.l  #AUDIO_BUF_SIZE,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        tst.l   d0
        ble.s   .rz
        cmp.l   #AUDIO_BUF_SIZE,d0
        bge.s   .rd
        lea     (a2,d0.l),a0
        move.l  #AUDIO_BUF_SIZE,d1
        sub.l   d0,d1
.rp:    clr.b   (a0)+
        subq.l  #1,d1
        bgt.s   .rp
        bra.s   .rd
.rz:    move.w  #(AUDIO_BUF_SIZE/4)-1,d0
.rzz:   clr.l   (a2)+
        dbf     d0,.rzz
.rd:    movem.l (sp)+,d0-d3/a0-a1/a6
        rts

build_paths:
        move.l  arg_ptr(pc),a0
        move.l  arg_len(pc),d0
        ble.s   .bf
        lea     path_r32,a1
        lea     path_pcm,a2
.sk:    tst.l   d0
        ble.s   .bf
        cmp.b   #' ',(a0)
        bne.s   .cp
        addq.l  #1,a0
        subq.l  #1,d0
        bra.s   .sk
.cp:    move.b  (a0)+,d1
        beq.s   .en
        cmp.b   #10,d1
        beq.s   .en
        cmp.b   #13,d1
        beq.s   .en
        cmp.b   #' ',d1
        beq.s   .en
        move.b  d1,(a1)+
        move.b  d1,(a2)+
        subq.l  #1,d0
        bgt.s   .cp
.en:    move.b  #'.',(a1)+
        move.b  #'r',(a1)+
        move.b  #'3',(a1)+
        move.b  #'2',(a1)+
        clr.b   (a1)
        move.b  #'.',(a2)+
        move.b  #'p',(a2)+
        move.b  #'c',(a2)+
        move.b  #'m',(a2)+
        clr.b   (a2)
        moveq   #1,d0
        rts
.bf:    moveq   #0,d0
        rts

        cnop    0,4
arg_ptr:       dc.l 0
arg_len:       dc.l 0
dos_base:      dc.l 0
gfx_base:      dc.l 0
old_acti_view: dc.l 0
fh_r32:        dc.l 0
fh_pcm:        dc.l 0
frame_count:   dc.l 0
hw_vbl_cnt:    dc.l 0
cur_fidx:      dc.l 0
f_flag:        dc.l 0
disp_ptr:      dc.l 0
draw_ptr:      dc.l 0
pcm_buf_idx:   dc.w 0
exit_armed:    dc.b 0
vbl_srv_on:    dc.b 0
        cnop    0,4
vbl_int_node:
        dc.l    0,0
        dc.b    2,0
        dc.l    vbl_name
        dc.l    0
        dc.l    vbl_server
dos_name:      dc.b "dos.library",0
gfx_name:      dc.b "graphics.library",0
vbl_name:      dc.b "Raster32_VBL",0
r32_hdr:       ds.b 16
pal_buf:       ds.w 32
path_r32:      ds.b 128
path_pcm:      ds.b 128

        section chip_cop,data_c
        cnop    0,8
copper_list:
        dc.w    $0100,$5200             ; BPLCON0: 5 bpl (32 kol.), COLOR, LORES (bez przeplotu!)
        dc.w    $0102,$0000
        dc.w    $0104,$0024
        dc.w    $0106,$0000
        dc.w    $01fc,$0000             ; FMODE: 16-bit standard PAL LORES (100% zgodny!)
        dc.w    $008e,$4481             ; DIWSTRT (centrowane 320x200 w PAL)
        dc.w    $0090,$0cc1             ; DIWSTOP
        dc.w    $0092,$0038             ; DDFSTRT
        dc.w    $0094,$00d0             ; DDFSTOP (40 B / linia)
        dc.w    $0108,$0000             ; BPL1MOD = 0 (progressive!)
        dc.w    $010a,$0000             ; BPL2MOD = 0
cop_bpls:
        dc.w    $00e0,0,$00e2,0
        dc.w    $00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0
        dc.w    $00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0
cop_pal:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $01a0,0,$01a2,0,$01a4,0,$01a6,0,$01a8,0,$01aa,0,$01ac,0,$01ae,0
        dc.w    $01b0,0,$01b2,0,$01b4,0,$01b6,0,$01b8,0,$01ba,0,$01bc,0,$01be,0
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_buf_a: ds.b RAW_FRAME_SZ
bpl_buf_b: ds.b RAW_FRAME_SZ

        section audio_chip,bss_c
        cnop    0,8
aud_buf_0: ds.b AUDIO_BUF_SIZE
aud_buf_1: ds.b AUDIO_BUF_SIZE

        section fast_buf,bss_p
        cnop    0,4
comp_buf:  ds.b 42000
        end
