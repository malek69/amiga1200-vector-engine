; ============================================================================
; r256_player.s - ODTWARZACZ AGA 640x480x256 @ 25 FPS (8 bitplanow, 24-bit RGB)
; Ustawienia THEA1200 zgodne z Astral Frontier: PAL HIRES LACE + LOF,
; BEAMCON0=$0020, FMODE=$0003, BPL1MOD=BPL2MOD=$0050, BPLCON0=$0215/$8215.
; Format pliku: magic 'R256', frame_count.l, audio_hz.l, flags.l
; Wywolanie CLI: R256_PLAY DH0:fluke256
; ============================================================================

        machine 68020
        section code,code

BPL_SZ      equ 38400                   ; 80 B * 480 linii
RAW_SZ      equ 307200                  ; 8 * 38400 B (640x480x256)
AUDIO_BUF   equ 8192
AUD_PERIOD  equ 252                     ; ~14075 Hz PAL

start:
        move.l  a0,arg_ptr
        move.l  d0,arg_len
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
        move.l  d0,fh_data
        beq.w   close_dos

        move.l  fh_data(pc),d1
        move.l  #hdr_buf,d2
        moveq   #16,d3
        jsr     -42(a6)
        cmp.l   #16,d0
        bne.w   close_data
        cmp.l   #'R256',hdr_buf
        bne.w   close_data
        move.l  hdr_buf+4,frame_count

        move.l  #path_pcm,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_pcm

        bsr.w   sys_takeover
        tst.l   d0
        beq.w   close_pcm
        bsr.w   setup_paula
        clr.l   hw_vbl_cnt
        clr.l   cur_fidx
        clr.b   exit_armed

.loop:
        bsr.w   poll_paula
        move.l  hw_vbl_cnt(pc),d7
        lsr.l   #1,d7                   ; 25 FPS na 50 Hz VBL
        cmp.l   frame_count(pc),d7
        bhs.w   shutdown
.catch:
        move.l  cur_fidx(pc),d0
        cmp.l   d7,d0
        bhi.s   .chk
        bsr.w   r256_next_frame
        tst.l   d0
        bmi.w   shutdown
        addq.l  #1,cur_fidx
        bra.s   .catch
.chk:
        bsr.w   check_exit_key
        tst.l   d0
        beq.s   .loop

shutdown:
        bsr.w   sys_restore
close_pcm:
        move.l  fh_pcm(pc),d1
        beq.s   close_data
        move.l  dos_base(pc),a6
        jsr     -36(a6)
close_data:
        move.l  fh_data(pc),d1
        beq.s   close_dos
        move.l  dos_base(pc),a6
        jsr     -36(a6)
close_dos:
        move.l  dos_base(pc),a1
        beq.s   exit_only
        move.l  4.w,a6
        jsr     -414(a6)
exit_only:
        moveq   #0,d0
        rts

; ============================================================================
; Dekoder klatki R256 (640x480x8bpl = 307200 B) + paleta 24-bit AGA
; ============================================================================
r256_next_frame:
        movem.l d1-d6/a0-a3/a6,-(sp)
        move.l  dos_base(pc),a6
        move.l  fh_data(pc),d1
        move.l  #f_flag,d2
        moveq   #4,d3
        jsr     -42(a6)
        cmp.l   #4,d0
        bne.w   .eof
        move.l  f_flag(pc),d4
        beq.w   .same

        ; Jesli bit 30: nowa paleta 256 x 4B (0,R,G,B)
        btst    #30,d4
        beq.s   .nopal
        move.l  fh_data(pc),d1
        move.l  #pal_buf,d2
        move.l  #1024,d3
        jsr     -42(a6)
        cmp.l   #1024,d0
        bne.w   .eof
.nopal:
        move.l  d4,d3
        and.l   #$1fffffff,d3
        move.l  fh_data(pc),d1
        move.l  #lz_buf,d2
        jsr     -42(a6)
        move.l  d4,d3
        and.l   #$1fffffff,d3
        cmp.l   d3,d0
        bne.w   .eof

        btst    #29,d4                  ; bit 29 = XOR delta
        bne.s   .do_xor
        move.l  draw_ptr(pc),a1
        btst    #31,d4                  ; bit 31 = RAW 307200 B
        beq.s   .dlz
        lea     lz_buf,a0
        move.l  #(RAW_SZ/4)-1,d0
.rcp:   move.l  (a0)+,(a1)+
        subq.l  #1,d0
        bge.s   .rcp
        bra.s   .swp
.dlz:   lea     lz_buf,a0
        move.l  d3,d1
        bsr.w   lz4_decompress
        bra.s   .swp
.do_xor:
        lea     lz_buf,a0
        lea     xor_buf,a1
        move.l  d3,d1
        bsr.w   lz4_decompress
        lea     xor_buf,a0
        move.l  disp_ptr(pc),a2
        move.l  draw_ptr(pc),a1
        move.l  #(RAW_SZ/4)-1,d0
.xcp:   move.l  (a0)+,d1
        move.l  (a2)+,d2
        eor.l   d2,d1
        move.l  d1,(a1)+
        subq.l  #1,d0
        bge.s   .xcp

.swp:
        move.l  disp_ptr(pc),d0
        move.l  draw_ptr(pc),disp_ptr
        move.l  d0,draw_ptr
        move.l  disp_ptr(pc),a0
        lea     cop_bpls,a1
        moveq   #7,d0
.sb:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        add.l   #BPL_SZ,a0
        dbf     d0,.sb

        btst    #30,d4
        beq.s   .same
        bsr.w   apply_aga_pal256
.same:
        movem.l (sp)+,d1-d6/a0-a3/a6
        moveq   #0,d0
        rts
.eof:
        movem.l (sp)+,d1-d6/a0-a3/a6
        moveq   #-1,d0
        rts

; Zapis 256 kolorow 24-bit RGB do AGA ($DFF106 BPLCON3 + $DFF180..$DFF1BE)
apply_aga_pal256:
        movem.l d0-d6/a0-a2,-(sp)
        lea     pal_buf,a0
        lea     $dff000,a2
        moveq   #0,d5                   ; bank 0..7
.bnk:   move.w  d5,d6
        ror.w   #3,d6                   ; bank << 13
        ; Pass 0: wysokie nibble (LOCT = 0)
        move.w  d6,$106(a2)
        lea     $180(a2),a1
        move.l  a0,a3
        moveq   #31,d0
.hi:    addq.l  #1,a3                   ; pomin 0x00
        moveq   #0,d1
        moveq   #0,d2
        move.b  (a3)+,d1                ; R
        lsr.b   #4,d1
        lsl.w   #8,d1
        move.b  (a3)+,d2                ; G
        and.b   #$f0,d2
        or.w    d2,d1
        move.b  (a3)+,d2                ; B
        lsr.b   #4,d2
        or.w    d2,d1
        move.w  d1,(a1)+
        dbf     d0,.hi
        ; Pass 1: niskie nibble (LOCT = 1 = $0200)
        move.w  d6,d1
        or.w    #$0200,d1
        move.w  d1,$106(a2)
        lea     $180(a2),a1
        moveq   #31,d0
.lo:    addq.l  #1,a0                   ; pomin 0x00
        moveq   #0,d1
        moveq   #0,d2
        move.b  (a0)+,d1                ; R
        and.b   #$0f,d1
        lsl.w   #8,d1
        move.b  (a0)+,d2                ; G
        and.b   #$0f,d2
        lsl.w   #4,d2
        or.w    d2,d1
        move.b  (a0)+,d2                ; B
        and.b   #$0f,d2
        or.w    d2,d1
        move.w  d1,(a1)+
        dbf     d0,.lo
        addq.w  #1,d5
        cmp.w   #8,d5
        blo.s   .bnk
        move.w  #0,$106(a2)
        movem.l (sp)+,d0-d6/a0-a2
        rts

; ============================================================================
; Dekompresja bloku LZ4: a0=src, d1=src_len, a1=dst
; ============================================================================
lz4_decompress:
        movem.l d0-d5/a0-a3,-(sp)
        lea     (a0,d1.l),a2
.tok:   cmp.l   a2,a0
        bhs.s   .dn
        moveq   #0,d0
        move.b  (a0)+,d0
        move.l  d0,d2
        lsr.w   #4,d2
        beq.s   .mtch
        cmp.w   #15,d2
        bne.s   .lcp
.lx:    moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .lx
.lcp:   move.b  (a0)+,(a1)+
        subq.l  #1,d2
        bne.s   .lcp
.mtch:  cmp.l   a2,a0
        bhs.s   .dn
        moveq   #0,d4
        move.b  (a0)+,d4
        moveq   #0,d3
        move.b  (a0)+,d3
        lsl.w   #8,d3
        or.w    d3,d4
        move.l  a1,a3
        sub.l   d4,a3
        move.l  d0,d2
        and.l   #15,d2
        cmp.w   #15,d2
        bne.s   .m4
.mx:    moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .mx
.m4:    addq.l  #4,d2
.mcp:   move.b  (a3)+,(a1)+
        subq.l  #1,d2
        bne.s   .mcp
        bra.s   .tok
.dn:    movem.l (sp)+,d0-d5/a0-a3
        rts

; ============================================================================
; System takeover & VBL LOF (Astral Frontier standard PAL)
; ============================================================================
sys_takeover:
        move.l  4.w,a6
        lea     gfx_name(pc),a1
        moveq   #0,d0
        jsr     -552(a6)
        move.l  d0,gfx_base
        beq.w   .fail
        move.l  d0,a6
        move.l  34(a6),old_acti_view
        sub.l   a1,a1
        jsr     -222(a6)
        jsr     -270(a6)
        jsr     -270(a6)

        lea     bpl_a,a0
        move.l  a0,disp_ptr
        lea     bpl_b,a0
        move.l  a0,draw_ptr
        move.l  disp_ptr(pc),a0
        lea     cop_bpls,a1
        moveq   #7,d0
.ib:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        add.l   #BPL_SZ,a0
        dbf     d0,.ib

        lea     $dff000,a5
        move.w  #$0020,$1dc(a5)         ; BEAMCON0 = standard PAL
        move.l  #cop_256,$80(a5)
        clr.w   $88(a5)
        move.w  #$83c0,$96(a5)          ; DMA: MASTER+BPL+COP

        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_node(pc),a1
        jsr     -168(a6)
        moveq   #1,d0
        rts
.fail:  moveq   #0,d0
        rts

sys_restore:
        lea     $dff000,a5
        move.w  #$000f,$96(a5)          ; wycisz audio DMA
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_node(pc),a1
        jsr     -174(a6)
        move.l  gfx_base(pc),a6
        move.l  38(a6),$dff080
        clr.w   $dff088
        move.l  old_acti_view(pc),a1
        jsr     -222(a6)
        jsr     -270(a6)
        move.l  gfx_base(pc),a1
        move.l  4.w,a6
        jsr     -414(a6)
        rts

vbl_server:
        ; Przelaczanie LOF dla prawdziwego PAL HIRES LACE (Astral Frontier)
        lea     $dff000,a0
        move.w  4(a0),d0                ; VPOSR
        btst    #15,d0
        bne.s   .shf
        move.w  #$8000,$2a(a0)          ; VPOSW: ustaw LOF (long frame)
        bra.s   .bpl
.shf:   move.w  #$0000,$2a(a0)          ; short frame
.bpl:   move.l  disp_ptr(pc),a1
        lea     cop_bpls,a0
        moveq   #7,d0
.vb:    move.l  a1,d1
        move.w  d1,6(a0)
        swap    d1
        move.w  d1,2(a0)
        addq.l  #8,a0
        add.l   #BPL_SZ,a1
        dbf     d0,.vb
        addq.l  #1,hw_vbl_cnt
        moveq   #0,d0
        rts

check_exit_key:
        move.b  $bfec01,d0
        not.b   d0
        ror.b   #1,d0
        cmp.b   #$45,d0                 ; ESC
        beq.s   .arm
        btst    #6,$bfe001              ; LMB
        beq.s   .arm
        tst.b   exit_armed
        beq.s   .no
        moveq   #1,d0
        rts
.arm:   move.b  #1,exit_armed
.no:    moveq   #0,d0
        rts

; Audio Paula DMA (double buffer 2 x 8 KB)
setup_paula:
        tst.l   fh_pcm
        beq.s   .no
        lea     aud_0,a0
        bsr.s   .rd
        lea     aud_1,a0
        bsr.s   .rd
        lea     $dff000,a5
        move.l  #aud_0,$a0(a5)
        move.w  #(AUDIO_BUF/2),$a4(a5)
        move.w  #AUD_PERIOD,$a6(a5)
        move.w  #64,$a8(a5)
        move.l  #aud_0,$b0(a5)
        move.w  #(AUDIO_BUF/2),$b4(a5)
        move.w  #AUD_PERIOD,$b6(a5)
        move.w  #64,$b8(a5)
        move.w  #$8203,$96(a5)
        clr.b   aud_idx
.no:    rts
.rd:    move.l  fh_pcm(pc),d1
        move.l  a0,d2
        move.l  #AUDIO_BUF,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        rts

poll_paula:
        tst.l   fh_pcm
        beq.s   .no
        lea     $dff000,a5
        move.w  $1e(a5),d0
        btst    #7,d0                   ; AUD0 IRQ bit
        beq.s   .no
        move.w  #$0080,$9c(a5)
        eor.b   #1,aud_idx
        tst.b   aud_idx
        beq.s   .b0
        move.l  #aud_1,$a0(a5)
        move.l  #aud_1,$b0(a5)
        lea     aud_0,a0
        bra.s   .rf
.b0:    move.l  #aud_0,$a0(a5)
        move.l  #aud_0,$b0(a5)
        lea     aud_1,a0
.rf:    move.l  fh_pcm(pc),d1
        move.l  a0,d2
        move.l  #AUDIO_BUF,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
.no:    rts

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
fh_data:       dc.l 0
fh_pcm:        dc.l 0
frame_count:   dc.l 0
hw_vbl_cnt:    dc.l 0
cur_fidx:      dc.l 0
f_flag:        dc.l 0
disp_ptr:      dc.l 0
draw_ptr:      dc.l 0
aud_idx:       dc.b 0
exit_armed:    dc.b 0
        cnop    0,4
vbl_node:
        dc.l    0,0
        dc.b    2,0
        dc.l    vbl_name
        dc.l    0
        dc.l    vbl_server
dos_name:      dc.b "dos.library",0
gfx_name:      dc.b "graphics.library",0
vbl_name:      dc.b "R256_VBL",0
hdr_buf:       ds.b 16
path_r32:      ds.b 128
path_pcm:      ds.b 128

        section chip_cop,data_c
        cnop    0,8
cop_256:
        dc.w    $0100,$8215             ; 8 bpl (256 kol.!), HIRES, LACE, PAL
        dc.w    $0102,$0000
        dc.w    $0104,$0024
        dc.w    $0106,$0000
        dc.w    $01fc,$0003             ; 4x fetch AGA (obowiazkowe dla 640x480x8!)
        dc.w    $008e,$2c81
        dc.w    $0090,$1cc1
        dc.w    $0092,$0038
        dc.w    $0094,$00c0
        dc.w    $0108,$0050
        dc.w    $010a,$0050
cop_bpls:
        dc.w    $00e0,0,$00e2,0
        dc.w    $00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0
        dc.w    $00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0
        dc.w    $00f4,0,$00f6,0
        dc.w    $00f8,0,$00fa,0
        dc.w    $00fc,0,$00fe,0
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_a:  ds.b RAW_SZ                     ; 307200 B (8 x 38400 B)
bpl_b:  ds.b RAW_SZ                     ; 307200 B -> razem 600 KB Chip RAM!

        section audio_chip,bss_c
        cnop    0,8
aud_0:  ds.b AUDIO_BUF
aud_1:  ds.b AUDIO_BUF

        section fast_buf,bss_p
        cnop    0,4
pal_buf: ds.b 1024
lz_buf:  ds.b 310000
xor_buf: ds.b RAW_SZ
        end
