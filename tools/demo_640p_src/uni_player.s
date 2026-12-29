; ============================================================================
; uni_player.s - UNIWERSALNY ODTWARZACZ DLA AMIGA 1200 / THEA1200
; Jedna binarka (~6 KB) laczaca oba silniki ze wspolnym audio Paula DMA!
;   1. Silnik wektorowy 640x480 @ 50 FPS (V64P / V64C / V64L / V64Q + op=-2)
;   2. Silnik rastrowy  320x200 @ 25 FPS (R32L, 32 kolory PLANAR + LZ4)
; Autodetekcja po pliku: najpierw <base>.v64, potem <base>.r32!
; Wywolanie CLI: UNI_PLAY DH0:badapple  lub  UNI_PLAY DH0:hero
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
AUDIO_PER      equ 252                  ; 14075 Hz (stary .pcm 8-bit)
AUDIO_PER_14   equ 126                  ; 28150 Hz (nowy .p14 14-bit Paula!)
AUD2LCH        equ $0c0
AUD2LEN        equ $0c4
AUD2PER        equ $0c6
AUD2VOL        equ $0c8
AUD3LCH        equ $0d0
AUD3LEN        equ $0d4
AUD3PER        equ $0d6
AUD3VOL        equ $0d8
STREAM_BUF_SZ  equ 262144
BPL_SZ_R32     equ 8000
RAW_SZ_R32     equ 40000
BPL_SIZE       equ 38400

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

        ; Autodetekcja: 1) sprobuj <base>.v64  2) sprobuj <base>.r32
        move.l  dos_base(pc),a6
        move.l  #path_v64,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_data
        beq.s   .try_r32
        move.b  #1,play_mode            ; 1 = VECTOR
        bra.s   .mode_ok
.try_r32:
        move.l  #path_r32,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_data
        beq.w   close_dos
        move.b  #2,play_mode            ; 2 = RASTER 32c

.mode_ok:
        ; Odczytaj 16-bajtowy naglowek
        move.l  fh_data(pc),d1
        move.l  #hdr_buf,d2
        moveq   #16,d3
        jsr     -42(a6)
        cmp.l   #16,d0
        bne.w   close_data

        ; Otworz opcjonalne audio: najpierw <base>.p14 (14-bit 28150Hz), potem <base>.pcm (8-bit 14075Hz)
        clr.b   is_p14
        move.l  #path_p14,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_pcm
        beq.s   .try_pcm8
        move.b  #1,is_p14
        bra.s   .aud_ok
.try_pcm8:
        move.l  #path_pcm,d1
        move.l  #1005,d2
        jsr     -30(a6)
        move.l  d0,fh_pcm
.aud_ok:

        ; Przelacz na odpowiedni silnik (UMF2/UMFL glowny + zgodnosc V64*/R32L/UMF1/AXV1)
        cmp.l   #'UMFL',hdr_buf
        beq.w   run_umf2_engine
        cmp.l   #'UMF2',hdr_buf
        beq.w   run_umf2_engine
        cmp.l   #'UMF1',hdr_buf
        beq.w   run_umf_engine
        cmp.l   #'AXV1',hdr_buf
        beq.w   run_axv_engine
        cmp.b   #1,play_mode
        beq.w   run_vector_engine
        bra.w   run_raster_engine

; ============================================================================
; SILNIK 1: WEKTOROWY 640x480 @ 50 FPS (V64P / V64C / V64L / V64Q)
; ============================================================================
run_vector_engine:
        clr.b   is_v64c
        clr.b   is_v64l
        clr.b   is_v64q
        cmp.l   #'V64P',hdr_buf
        beq.s   .vh_ok
        cmp.l   #'V64C',hdr_buf
        beq.s   .vh_c
        cmp.l   #'V64L',hdr_buf
        beq.s   .vh_l
        cmp.l   #'V64Q',hdr_buf
        beq.s   .vh_q
        cmp.l   #'V64G',hdr_buf
        bne.w   close_pcm
        bsr.w   init_vec_copper_grad    ; V64G: wlacz 60-paskowy Copper gradient COLOR0!
        bra.s   .vh_l                   ; bez 8B naglowka palety V64Q (idzie w op=-2!)
.vh_q:  move.b  #1,is_v64q
.vh_l:  move.b  #1,is_v64l
.vh_c:  move.b  #1,is_v64c
.vh_ok:
        move.l  hdr_buf+4,frame_count
        bsr.w   vec_sys_takeover
        tst.l   d0
        beq.w   close_pcm

        ; Jesli V64Q: odczytaj 8 B palety RGB12 do cop_v_c0..c3
        tst.b   is_v64q
        beq.s   .no_vpal
        move.l  dos_base(pc),a6
        move.l  fh_data(pc),d1
        move.l  #v_pal_buf,d2
        moveq   #8,d3
        jsr     -42(a6)
        cmp.l   #8,d0
        bne.s   .no_vpal
        lea     v_pal_buf(pc),a0
        move.w  (a0)+,cop_v_c0
        move.w  (a0)+,cop_v_c1
        move.w  (a0)+,cop_v_c2
        move.w  (a0)+,cop_v_c3
.no_vpal:
        bsr.w   init_fill_lut
        bsr.w   stream_reset
        bsr.w   setup_paula_stream
        clr.l   hw_vbl_cnt
        clr.l   stream_fidx
        clr.l   target_frame
        clr.b   has_bpl2
        clr.b   bpl2_dirty
        clr.b   exit_armed

.v_loop:
        bsr.w   poll_paula_dma
        move.l  hw_vbl_cnt(pc),d0
        btst    #3,hdr_buf+15           ; flags bit 3 = 25 FPS
        beq.s   .v_50
        lsr.l   #1,d0
.v_50:
        cmp.l   frame_count(pc),d0
        bhs.w   vec_shutdown
        move.l  d0,target_frame
.v_catch:
        move.l  stream_fidx(pc),d0
        cmp.l   target_frame(pc),d0
        bhi.s   .v_chk
        bsr.w   read_next_v64_frame
        tst.l   d0
        bmi.w   vec_shutdown
        beq.s   .v_same
        bsr.w   vec_clear_fast
        bsr.w   play_stream_frame
        bsr.w   vec_copy_fast_to_bpl
        bsr.w   vec_swap_bpl
.v_same:
        addq.l  #1,stream_fidx
        bra.s   .v_catch
.v_chk:
        bsr.w   check_exit_key
        tst.l   d0
        beq.s   .v_loop

vec_shutdown:
        bsr.w   common_sys_restore
        bra.w   close_pcm

; ============================================================================
; SILNIK 3: UNIWERSALNY KOMPOZYTOR KLATKI UMF1 (modularne "robaczki")
; Naglowek 16B: 'UMF1', frame_count.l, audio_hz.l, flags.l
; Kazda klatka: frame_len.u16 (0 = bez zmian) + strumien opcode'ow (u16 BE):
;   0 = UMF_END          (koniec klatki -> kopiuj & swap)
;   1 = UMF_PAL4         (4 slowa RGB12 -> cop_v_c0..c3)
;   2 = UMF_CLEAR        (wyczysc fast_bpl1 + fast_bpl2)
;   3 = UMF_RECT         (op.u16, x1.u16, y1.u16, x2.u16, y2.u16 -> XOR fill)
;   4 = UMF_VEC          (op.i16, cnt.u16, x0.i16, y0.i16, ... -> draw_polygon_mode)
;   5 = UMF_WORM         (op.u16, x.i16, y.i16, dx.i16, dy.i16, steps.u16, size.u16)
; ============================================================================
run_umf_engine:
        move.l  hdr_buf+4,frame_count
        bsr.w   vec_sys_takeover
        tst.l   d0
        beq.w   close_pcm
        bsr.w   init_fill_lut
        bsr.w   stream_reset
        bsr.w   setup_paula_stream
        clr.l   hw_vbl_cnt
        clr.l   stream_fidx
        clr.l   target_frame
        clr.b   has_bpl2
        clr.b   bpl2_dirty
        clr.b   exit_armed

.u_loop:
        bsr.w   poll_paula_dma
        move.l  hw_vbl_cnt(pc),d0
        cmp.l   frame_count(pc),d0
        bhs.w   vec_shutdown
        move.l  d0,target_frame
.u_catch:
        move.l  stream_fidx(pc),d0
        cmp.l   target_frame(pc),d0
        bhi.s   .u_chk
        bsr.w   read_next_v64_frame
        tst.l   d0
        bmi.w   vec_shutdown
        beq.s   .u_same
        bsr.w   exec_umf_frame
        bsr.w   vec_copy_fast_to_bpl
        bsr.w   vec_swap_bpl
.u_same:
        addq.l  #1,stream_fidx
        bra.s   .u_catch
.u_chk:
        bsr.w   check_exit_key
        tst.l   d0
        beq.s   .u_loop
        bra.w   vec_shutdown

exec_umf_frame:
        movem.l d0-d7/a0-a3,-(sp)
        lea     cur_frame_buf,a0
.um_next:
        move.w  (a0)+,d0
        beq.w   .um_done                ; 0 = UMF_END
        cmp.w   #1,d0
        beq.s   .um_pal4
        cmp.w   #2,d0
        beq.s   .um_clr
        cmp.w   #3,d0
        beq.s   .um_rect
        cmp.w   #4,d0
        beq.s   .um_vec
        cmp.w   #5,d0
        beq.s   .um_worm
        bra.w   .um_done                ; nieznany opcode -> zakoncz bezpiecznie

.um_pal4:
        move.w  (a0)+,cop_v_c0
        move.w  (a0)+,cop_v_c1
        move.w  (a0)+,cop_v_c2
        move.w  (a0)+,cop_v_c3
        bra.s   .um_next

.um_clr:
        ; vec_clear_fast nadpisuje a0/d0/d1 — musimy zachowac kursor strumienia
        move.l  a0,-(sp)
        bsr.w   vec_clear_fast
        move.l  (sp)+,a0
        bra.s   .um_next

.um_rect:
        ; Prosty prostokat przez draw_polygon_mode (4 wierzcholki na stosie!)
        move.w  (a0)+,d0                ; op: 0/1 = bpl1, 2/3 = bpl2
        move.w  (a0)+,d1                ; x1
        move.w  (a0)+,d2                ; y1
        move.w  (a0)+,d3                ; x2
        move.w  (a0)+,d4                ; y2
        lea     umf_rect_poly(pc),a1
        move.w  #4,(a1)
        move.w  d1,2(a1)
        move.w  d2,4(a1)
        move.w  d3,6(a1)
        move.w  d2,8(a1)
        move.w  d3,10(a1)
        move.w  d4,12(a1)
        move.w  d1,14(a1)
        move.w  d4,16(a1)
        bsr.w   draw_polygon_mode
        bra.w   .um_next

.um_vec:
        move.w  (a0)+,d0                ; op: 0/1 = bpl1, 2/3 = bpl2
        move.l  a0,a1
        bsr.w   draw_polygon_mode
        moveq   #0,d1
        move.w  (a0)+,d1                ; liczba wierzcholkow
        lsl.l   #2,d1
        add.l   d1,a0
        bra.w   .um_next

.um_worm:
        ; Proceduralny "robaczek": 14B opisuje serie steps kwadratow size x size
        move.w  (a0)+,d0                ; op: 0/1 = bpl1, 2/3 = bpl2
        move.w  (a0)+,d1                ; x startowy
        move.w  (a0)+,d2                ; y startowy
        move.w  (a0)+,d3                ; dx (krok X)
        move.w  (a0)+,d4                ; dy (krok Y)
        move.w  (a0)+,d5                ; liczba krokow
        move.w  (a0)+,d6                ; rozmiar kwadratu
        subq.w  #1,d5
        bmi.w   .um_next
.uw_lp:
        lea     umf_rect_poly(pc),a1
        move.w  d1,d7
        add.w   d6,d7                   ; x2 = x + size
        move.w  #4,(a1)
        move.w  d1,2(a1)
        move.w  d2,4(a1)
        move.w  d7,6(a1)
        move.w  d2,8(a1)
        move.w  d7,10(a1)
        move.w  d2,d7
        add.w   d6,d7                   ; y2 = y + size
        move.w  d7,12(a1)
        move.w  d1,14(a1)
        move.w  d7,16(a1)
        bsr.w   draw_polygon_mode
        add.w   d3,d1
        add.w   d4,d2
        dbf     d5,.uw_lp
        bra.w   .um_next

.um_done:
        movem.l (sp)+,d0-d7/a0-a3
        rts

; ============================================================================
; SILNIK 4: AXV1 ("Amiga-Xvid") 640x480 @ 50 FPS (makrobloki 16x16 + MV!)
; Naglowek 16B: 'AXV1', frame_count.l, audio_hz.l, flags.l
; Kazda klatka: frame_len.u16 (0 = bez zmian) + strumien opcode'ow (u16 BE):
;   0 = AXV_END          (koniec klatki -> kopiuj do ref, ekranu & swap)
;   1 = AXV_PAL4         (4 slowa RGB12 -> cop_v_c0..c3)
;   2 = AXV_CLEAR        (wyczysc fast_bpl1 + fast_bpl2)
;   3 = AXV_PLANE        (plane.u16 [0/1] + RLE/MV blokow 16x16 dla 1200 blokow)
;   4 = AXV_VEC          (op.i16, cnt.u16, x0.i16, y0.i16, ... -> warstwa wekt.)
; ============================================================================
run_umf2_engine:
run_axv_engine:
        clr.b   is_v64c
        clr.b   is_v64l
        clr.b   is_v64q
        clr.b   is_4bpl
        move.w  #$a205,cop_v_bplcon0    ; 2 bpl, HIRES, LACE, PAL
        cmp.l   #'UMFL',hdr_buf
        bne.s   .no_ul
        move.b  #1,is_v64l              ; UMFL = UMF2 + blokowy LZ4!
.no_ul:
        btst    #5,hdr_buf+15           ; flags bit 5 (0x20) = tryb 4 bpl (16 kolorow)!
        beq.s   .no_4b
        move.b  #1,is_4bpl
        move.w  #$c205,cop_v_bplcon0    ; 4 bpl, HIRES, LACE, PAL (16 kolorow)
.no_4b:
        btst    #4,hdr_buf+15           ; flags bit 4 (0x10) = wlacz 60-paskowy Copper gradient!
        beq.s   .no_ug
        bsr.w   init_vec_copper_grad
.no_ug:
        move.l  hdr_buf+4,frame_count
        bsr.w   vec_sys_takeover
        tst.l   d0
        beq.w   close_pcm
        bsr.w   init_fill_lut
        bsr.w   stream_reset
        bsr.w   setup_paula_stream
        bsr.w   axv_clear_all
        clr.l   hw_vbl_cnt
        clr.l   stream_fidx
        clr.l   target_frame
        clr.b   has_bpl2
        clr.b   bpl2_dirty
        clr.b   exit_armed

.ax_loop:
        bsr.w   poll_paula_dma
        move.l  hw_vbl_cnt(pc),d0
        btst    #3,hdr_buf+15           ; flags bit 3 (0x08) = 25 FPS (polowa 50 Hz)
        beq.s   .ax_50
        lsr.l   #1,d0
.ax_50:
        cmp.l   frame_count(pc),d0
        bhs.w   vec_shutdown
        move.l  d0,target_frame
.ax_catch:
        move.l  stream_fidx(pc),d0
        cmp.l   target_frame(pc),d0
        bhi.s   .ax_chk
        bsr.w   read_next_v64_frame
        tst.l   d0
        bmi.w   vec_shutdown
        beq.s   .ax_same
        bsr.w   exec_axv_frame
        bsr.w   axv_copy_fast_to_ref
        bsr.w   vec_copy_fast_to_bpl
        bsr.w   vec_swap_bpl
.ax_same:
        addq.l  #1,stream_fidx
        bra.s   .ax_catch
.ax_chk:
        bsr.w   check_exit_key
        tst.l   d0
        beq.s   .ax_loop
        bra.w   vec_shutdown

axv_clear_all:
        lea     fast_bpl1,a0
        move.w  #9599,d0
        moveq   #0,d1
.ac1:   move.l  d1,(a0)+
        dbf     d0,.ac1
        lea     fast_bpl2,a0
        move.w  #9599,d0
.ac2:   move.l  d1,(a0)+
        dbf     d0,.ac2
        lea     axv_ref1,a0
        move.w  #9599,d0
.ar1:   move.l  d1,(a0)+
        dbf     d0,.ar1
        lea     axv_ref2,a0
        move.w  #9599,d0
.ar2:   move.l  d1,(a0)+
        dbf     d0,.ar2
        tst.b   is_4bpl
        beq.s   .ac_dn
        lea     fast_bpl3,a0
        move.w  #9599,d0
.ac3:   move.l  d1,(a0)+
        dbf     d0,.ac3
        lea     fast_bpl4,a0
        move.w  #9599,d0
.ac4:   move.l  d1,(a0)+
        dbf     d0,.ac4
        lea     axv_ref3,a0
        move.w  #9599,d0
.ar3:   move.l  d1,(a0)+
        dbf     d0,.ar3
        lea     axv_ref4,a0
        move.w  #9599,d0
.ar4:   move.l  d1,(a0)+
        dbf     d0,.ar4
.ac_dn: rts

axv_copy_fast_to_ref:
        lea     fast_bpl1,a0
        lea     axv_ref1,a1
        move.w  #2399,d0
.cr1:   move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.cr1
        tst.b   has_bpl2
        bne.s   .cr2_go
        tst.b   bpl2_dirty
        beq.s   .cr3_ck
.cr2_go:
        lea     fast_bpl2,a0
        lea     axv_ref2,a1
        move.w  #2399,d0
.cr2:   move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.cr2
.cr3_ck:
        tst.b   is_4bpl
        beq.s   .cr_dn
        lea     fast_bpl3,a0
        lea     axv_ref3,a1
        move.w  #2399,d0
.cr3:   move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.cr3
        lea     fast_bpl4,a0
        lea     axv_ref4,a1
        move.w  #2399,d0
.cr4:   move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.cr4
.cr_dn: rts

exec_axv_frame:
        movem.l d0-d7/a0-a6,-(sp)
        lea     cur_frame_buf,a0
.ax_next:
        move.w  (a0)+,d0
        beq.w   .ax_done                ; 0 = AXV_END
        cmp.w   #1,d0
        beq.w   .ax_pal4
        cmp.w   #2,d0
        beq.w   .ax_clr
        cmp.w   #3,d0
        beq.w   .ax_pln
        cmp.w   #4,d0
        beq.w   .ax_vec
        cmp.w   #5,d0
        beq.w   .ax_rect
        cmp.w   #6,d0
        beq.w   .ax_worm
        cmp.w   #7,d0
        beq.w   .ax_bplcon
        cmp.w   #8,d0
        beq.w   .ax_pale
        cmp.w   #9,d0
        beq.w   .ax_vql
        cmp.w   #10,d0
        beq.w   .ax_gmc
        cmp.w   #11,d0
        beq.w   .ax_vecc
        cmp.w   #12,d0
        beq.w   .ax_grad60
        cmp.w   #13,d0
        beq.w   .ax_spr0_pos
        cmp.w   #14,d0
        beq.w   .ax_spr0_data
        cmp.w   #15,d0
        beq.w   .ax_pal24
        cmp.w   #16,d0
        beq.w   .ax_pal16
        cmp.w   #17,d0
        beq.w   .ax_pal16_24
        bra.w   .ax_done

.ax_pal4:
        move.w  (a0)+,cop_v_c0
        move.w  (a0)+,cop_v_c1
        move.w  (a0)+,cop_v_c2
        move.w  (a0)+,cop_v_c3
        bra.w   .ax_next

.ax_clr:
        move.l  a0,-(sp)
        bsr.w   vec_clear_fast
        move.l  (sp)+,a0
        bra.w   .ax_next

.ax_pln:
        move.w  (a0)+,d0                ; 0 = bpl1, 1 = bpl2
        bsr.w   axv_decode_plane
        bra.w   .ax_next

.ax_vec:
        move.w  (a0)+,d0
        move.l  a0,a1
        bsr.w   draw_polygon_mode
        moveq   #0,d1
        move.w  (a0)+,d1
        lsl.l   #2,d1
        add.l   d1,a0
        bra.w   .ax_next

.ax_rect:
        move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        move.w  (a0)+,d3
        move.w  (a0)+,d4
        lea     umf_rect_poly(pc),a1
        move.w  #4,(a1)
        move.w  d1,2(a1)
        move.w  d2,4(a1)
        move.w  d3,6(a1)
        move.w  d2,8(a1)
        move.w  d3,10(a1)
        move.w  d4,12(a1)
        move.w  d1,14(a1)
        move.w  d4,16(a1)
        bsr.w   draw_polygon_mode
        bra.w   .ax_next

.ax_worm:
        move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        move.w  (a0)+,d3
        move.w  (a0)+,d4
        move.w  (a0)+,d5
        move.w  (a0)+,d6
        subq.w  #1,d5
        bmi.w   .ax_next
.axw_lp:
        lea     umf_rect_poly(pc),a1
        move.w  d1,d7
        add.w   d6,d7
        move.w  #4,(a1)
        move.w  d1,2(a1)
        move.w  d2,4(a1)
        move.w  d7,6(a1)
        move.w  d2,8(a1)
        move.w  d7,10(a1)
        move.w  d2,d7
        add.w   d6,d7
        move.w  d7,12(a1)
        move.w  d1,14(a1)
        move.w  d7,16(a1)
        bsr.w   draw_polygon_mode
        add.w   d3,d1
        add.w   d4,d2
        dbf     d5,.axw_lp
        bra.w   .ax_next

.ax_bplcon:
        move.w  (a0)+,cop_v_bplcon0
        bra.w   .ax_next

.ax_pale:
        move.w  (a0)+,d0                ; idx 0..3
        move.w  (a0)+,d1                ; RGB12
        cmp.w   #0,d0
        bne.s   .pe1
        move.w  d1,cop_v_c0
        bra.w   .ax_next
.pe1:   cmp.w   #1,d0
        bne.s   .pe2
        move.w  d1,cop_v_c1
        bra.w   .ax_next
.pe2:   cmp.w   #2,d0
        bne.s   .pe3
        move.w  d1,cop_v_c2
        bra.w   .ax_next
.pe3:   move.w  d1,cop_v_c3
        bra.w   .ax_next

.ax_vql:
        ; UMF_VQ_LOAD: count.u16, start_idx.u16, count * 32B -> vq_codebook
        moveq   #0,d0
        move.w  (a0)+,d0                ; liczba wzorcow
        moveq   #0,d1
        move.w  (a0)+,d1                ; indeks poczatkowy
        lsl.l   #5,d1                   ; * 32 bajty
        lea     vq_codebook,a1
        add.l   d1,a1
        subq.w  #1,d0
        bmi.w   .ax_next
.vql_l: moveq   #7,d2
.vql_w: move.l  (a0)+,(a1)+
        dbf     d2,.vql_w
        dbf     d0,.vql_l
        bra.w   .ax_next

.ax_gmc:
        ; UMF_GMC: 1-punktowy globalny wektor ruchu (dx.i8, dy.i8)
        move.b  (a0)+,d0
        ext.w   d0
        move.w  d0,gmc_dx
        move.b  (a0)+,d0
        ext.w   d0
        move.w  d0,gmc_dy
        bra.w   .ax_next

.ax_vecc:
        ; UMF_VEC_C: op.i16, cnt.u16, x0.i16, y0.i16, potem delty int8 (esc $80 = i16)
        ; Dekoduje do dec_frame_buf i rysuje przez draw_polygon_mode
        move.w  (a0)+,d0                ; op: 0/1 = bpl1, 2/3 = bpl2
        lea     dec_frame_buf,a1
        move.w  (a0)+,d1                ; liczba wierzcholkow
        move.w  d1,(a1)+
        beq.w   .ax_next
        move.w  (a0)+,d2                ; x0
        move.w  (a0)+,d3                ; y0
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        subq.w  #2,d1
        bmi.s   .vc_drw
.vc_lp: move.b  (a0)+,d4
        cmp.b   #$80,d4
        beq.s   .vc_abs
        ext.w   d4
        add.w   d4,d2
        move.b  (a0)+,d4
        ext.w   d4
        add.w   d4,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.vc_lp
        bra.s   .vc_drw
.vc_abs:
        move.b  (a0)+,d2
        lsl.w   #8,d2
        move.b  (a0)+,d2
        move.b  (a0)+,d3
        lsl.w   #8,d3
        move.b  (a0)+,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.vc_lp
.vc_drw:
        ; Wyrownaj a0 do parzystego adresu przed kolejnym opcode'em
        move.l  a0,d4
        btst    #0,d4
        beq.s   .vc_al
        addq.l  #1,a0
.vc_al: lea     dec_frame_buf,a1
        bsr.w   draw_polygon_mode
        bra.w   .ax_next

.ax_grad60:
        ; UMF_GRAD60: 60 slow RGB12 (120 B) -> gradient Coppera COLOR0
        lea     cop_v_grad_ptrs(pc),a1
        moveq   #59,d2
.ag_cp: move.l  (a1)+,a2
        move.w  (a0)+,(a2)
        dbf     d2,.ag_cp
        bra.w   .ax_next

.ax_spr0_pos:
        ; UMF_SPR0_POS: HSTART.u16 (9-bit), VSTART.u16
        move.w  (a0)+,d2
        move.w  (a0)+,d3
        bsr.w   v_set_spr0_pos
        bra.w   .ax_next

.ax_spr0_data:
        ; UMF_SPR0_DATA: paleta (3 x u16 RGB12) + 64 B obrazu SPR0 16x16
        move.w  (a0)+,cop_v_s1
        move.w  (a0)+,cop_v_s2
        move.w  (a0)+,cop_v_s3
        lea     v_spr0_data+4,a1
        moveq   #15,d2
.as_cp: move.l  (a0)+,(a1)+
        dbf     d2,.as_cp
        bra.w   .ax_next

.ax_pal24:
        ; UMF_PAL24: 24-bit paleta AGA (4 x [R,G,B] = 12 B)
        ; v_apply_pal24 przesuwa a0 o dokladnie 12 B!
        bsr.w   v_apply_pal24
        bra.w   .ax_next

.ax_pal16:
        ; UMF_PAL16: 16 kolorow RGB12 (32 B) -> cop_v_c0..c15 (VBL, zero tearingu!)
        lea     cop_v_c0,a1
        moveq   #15,d2
.ap16:  move.w  (a0)+,(a1)
        addq.l  #4,a1
        dbf     d2,.ap16
        bra.w   .ax_next

.ax_pal16_24:
        ; UMF_PAL16_24: 16 kolorow 24-bit RGB (48 B: R,G,B) -> Copper LOCT=0 (hi) + LOCT=1 (lo)!
        ; ZERO pisania z CPU w trakcie rastera = ZERO tearingu!
        lea     cop_v_c0,a1             ; wysokie nibble (LOCT=0)
        lea     cop_v_c0_lo,a2          ; niskie nibble (LOCT=1)
        moveq   #15,d2
.ap24:  moveq   #0,d3
        moveq   #0,d4
        moveq   #0,d5
        move.b  (a0)+,d3                ; R
        move.b  (a0)+,d4                ; G
        move.b  (a0)+,d5                ; B
        ; hi = ((R>>4)<<8) | (G&$f0) | (B>>4)
        move.w  d3,d6
        lsr.w   #4,d6
        lsl.w   #8,d6
        move.w  d4,d7
        and.w   #$f0,d7
        or.w    d7,d6
        move.w  d5,d7
        lsr.w   #4,d7
        or.w    d7,d6
        move.w  d6,(a1)
        addq.l  #4,a1
        ; lo = ((R&$0f)<<8) | ((G&$0f)<<4) | (B&$0f)
        and.w   #$0f,d3
        lsl.w   #8,d3
        and.w   #$0f,d4
        lsl.w   #4,d4
        or.w    d4,d3
        and.w   #$0f,d5
        or.w    d5,d3
        move.w  d3,(a2)
        addq.l  #4,a2
        dbf     d2,.ap24
        bra.w   .ax_next

.ax_done:
        movem.l (sp)+,d0-d7/a0-a6
        rts

; Dekoduje 1200 makroblokow 16x16 dla jednej plaszczyzny (d0: 0=bpl1, 1=bpl2)
; Tagi bajtowe:
;   0x00..0x7F: SKIP (tag+1) blokow (kopiuj z ref w to samo miejsce)
;   0x80: FILL_ZERO (1 blok)
;   0x81: FILL_ONE  (1 blok)
;   0x82: FILL_RUN_ZERO (+ cnt.u8)
;   0x83: FILL_RUN_ONE  (+ cnt.u8)
;   0x84: MV     (+ dx.i8, dy.i8) — kompensacja ruchu z precyzja 1 px!
;   0x85: MV_XOR (+ dx.i8, dy.i8, 32B resztki) — MV + residual XOR!
;   0x86: RAW    (32B)
;   0x87: XOR_REF (32B)
;   0x88: MV_FAST_RUN (+ dx.i8, dy.i8, cnt.u8) — ten sam wektor dla cnt+1 blokow
axv_decode_plane:
        cmp.w   #3,d0
        beq.s   .ap_b4
        cmp.w   #2,d0
        beq.s   .ap_b3
        cmp.w   #1,d0
        beq.s   .ap_b2
        lea     fast_bpl1,a2
        lea     axv_ref1,a3
        bra.s   .ap_go
.ap_b2: lea     fast_bpl2,a2
        lea     axv_ref2,a3
        move.b  #1,has_bpl2
        bra.s   .ap_go
.ap_b3: lea     fast_bpl3,a2
        lea     axv_ref3,a3
        bra.s   .ap_go
.ap_b4: lea     fast_bpl4,a2
        lea     axv_ref4,a3
.ap_go:
        move.l  a3,a5                   ; a5 = ref_base
        moveq   #0,d2                   ; bx (0..39)
        moveq   #0,d3                   ; by (0..29)
        move.w  #1200,d7                ; pozostale bloki

.ap_lp:
        tst.w   d7
        ble.w   .ap_align
        moveq   #0,d0
        move.b  (a0)+,d0
        bpl.s   .ap_skip                ; 0x00..0x7F
        cmp.b   #$80,d0
        beq.w   .ap_fz
        cmp.b   #$81,d0
        beq.w   .ap_fo
        cmp.b   #$82,d0
        beq.w   .ap_fzx
        cmp.b   #$83,d0
        beq.w   .ap_fox
        cmp.b   #$84,d0
        beq.w   .ap_mv
        cmp.b   #$85,d0
        beq.w   .ap_mvx
        cmp.b   #$86,d0
        beq.w   .ap_raw
        cmp.b   #$87,d0
        beq.w   .ap_xr
        cmp.b   #$88,d0
        beq.w   .ap_mvr
        cmp.b   #$89,d0
        beq.w   .ap_vq
        cmp.b   #$8a,d0
        beq.w   .ap_vqr
        cmp.b   #$8b,d0
        beq.w   .ap_gmc_sk
        bra.w   .ap_align

; --- SKIP (tag+1 blokow) ---
.ap_skip:
        addq.w  #1,d0
.sk_l:  move.l  a2,a1
        move.l  a3,a4
        moveq   #15,d1
.sk_y:  move.w  (a4),(a1)
        lea     80(a1),a1
        lea     80(a4),a4
        dbf     d1,.sk_y
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .sk_l
        bra.w   .ap_lp

; --- FILL_ZERO (1) ---
.ap_fz: moveq   #0,d4
        bsr.s   .do_fill
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- FILL_ONE (1) ---
.ap_fo: moveq   #-1,d4
        bsr.s   .do_fill
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- FILL_RUN_ZERO (cnt+1) ---
.ap_fzx:
        moveq   #0,d0
        move.b  (a0)+,d0
        addq.w  #1,d0
        moveq   #0,d4
.fzx_l: bsr.s   .do_fill
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .fzx_l
        bra.w   .ap_lp

; --- FILL_RUN_ONE (cnt+1) ---
.ap_fox:
        moveq   #0,d0
        move.b  (a0)+,d0
        addq.w  #1,d0
        moveq   #-1,d4
.fox_l: bsr.s   .do_fill
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .fox_l
        bra.w   .ap_lp

.do_fill:
        move.l  a2,a1
        moveq   #15,d1
.df_y:  move.w  d4,(a1)
        lea     80(a1),a1
        dbf     d1,.df_y
        rts

; --- RAW (32B) ---
.ap_raw:
        move.l  a2,a1
        moveq   #15,d1
.rw_y:  move.b  (a0)+,d4
        lsl.w   #8,d4
        move.b  (a0)+,d4
        move.w  d4,(a1)
        lea     80(a1),a1
        dbf     d1,.rw_y
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- XOR_REF (32B) ---
.ap_xr:
        move.l  a2,a1
        move.l  a3,a4
        moveq   #15,d1
.xr_y:  move.b  (a0)+,d4
        lsl.w   #8,d4
        move.b  (a0)+,d4
        move.w  (a4),d5
        eor.w   d4,d5
        move.w  d5,(a1)
        lea     80(a1),a1
        lea     80(a4),a4
        dbf     d1,.xr_y
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- MV (+ dx.i8, dy.i8) ---
.ap_mv:
        move.b  (a0)+,d4
        ext.w   d4                      ; dx
        move.b  (a0)+,d5
        ext.w   d5                      ; dy
        bsr.w   .do_mv
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- MV_XOR (+ dx.i8, dy.i8, 32B resztki) ---
.ap_mvx:
        move.b  (a0)+,d4
        ext.w   d4
        move.b  (a0)+,d5
        ext.w   d5
        bsr.w   .do_mv
        move.l  a2,a1
        moveq   #15,d1
.mx_y:  move.b  (a0)+,d6
        lsl.w   #8,d6
        move.b  (a0)+,d6
        eor.w   d6,(a1)
        lea     80(a1),a1
        dbf     d1,.mx_y
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- MV_FAST_RUN (+ dx.i8, dy.i8, cnt.u8) ---
.ap_mvr:
        move.b  (a0)+,d4
        ext.w   d4
        move.b  (a0)+,d5
        ext.w   d5
        moveq   #0,d0
        move.b  (a0)+,d0
        addq.w  #1,d0
.mvr_l: bsr.w   .do_mv
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .mvr_l
        bra.w   .ap_lp

; --- VQ (1 bajt idx -> 32B z vq_codebook!) ---
.ap_vq:
        moveq   #0,d0
        move.b  (a0)+,d0
        lsl.l   #5,d0
        lea     vq_codebook,a4
        add.l   d0,a4
        move.l  a2,a1
        moveq   #15,d1
.vq_y:  move.w  (a4)+,(a1)
        lea     80(a1),a1
        dbf     d1,.vq_y
        bsr.w   .ap_step
        subq.w  #1,d7
        bra.w   .ap_lp

; --- VQ_RUN (idx.u8, cnt.u8) ---
.ap_vqr:
        moveq   #0,d4
        move.b  (a0)+,d4
        lsl.l   #5,d4
        lea     vq_codebook,a4
        add.l   d4,a4
        moveq   #0,d0
        move.b  (a0)+,d0
        addq.w  #1,d0
.vqr_l: move.l  a4,a6
        move.l  a2,a1
        moveq   #15,d1
.vqr_y: move.w  (a6)+,(a1)
        lea     80(a1),a1
        dbf     d1,.vqr_y
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .vqr_l
        bra.w   .ap_lp

; --- GMC_SKIP (cnt.u8 -> uzywa globalnego gmc_dx/gmc_dy!) ---
.ap_gmc_sk:
        move.w  gmc_dx(pc),d4
        move.w  gmc_dy(pc),d5
        moveq   #0,d0
        move.b  (a0)+,d0
        addq.w  #1,d0
.gmc_l: bsr.s   .do_mv
        bsr.w   .ap_step
        subq.w  #1,d7
        ble.w   .ap_align
        subq.w  #1,d0
        bgt.s   .gmc_l
        bra.w   .ap_lp

; Kopiuje 16x16 z ref_base z przesunieciem (d4=dx, d5=dy) z precyzja 1 px!
.do_mv:
        movem.l d0-d5,-(sp)
        move.w  d2,d0
        lsl.w   #4,d0
        add.w   d4,d0                   ; src_x
        bpl.s   .sx_ok
        moveq   #0,d0
.sx_ok: cmp.w   #624,d0
        ble.s   .sx_o2
        move.w  #624,d0
.sx_o2: move.w  d3,d1
        lsl.w   #4,d1
        add.w   d5,d1                   ; src_y
        bpl.s   .sy_ok
        moveq   #0,d1
.sy_ok: cmp.w   #464,d1
        ble.s   .sy_o2
        move.w  #464,d1
.sy_o2: mulu.w  #80,d1                  ; y_off
        move.w  d0,d4
        lsr.w   #4,d4                   ; word_x (0..39)
        and.w   #15,d0                  ; shift (0..15)
        add.w   d4,d4                   ; word_off = word_x * 2
        ext.l   d4
        add.l   d4,d1
        move.l  a5,a4
        add.l   d1,a4                   ; src ptr w ref
        move.l  a2,a1                   ; dst ptr w fast_bpl
        tst.w   d0
        bne.s   .mv_sh
        ; Przypadek szybki: przesuniecie wielokrotnoscia 16 px!
        moveq   #15,d1
.mv_al: move.w  (a4),(a1)
        lea     80(a4),a4
        lea     80(a1),a1
        dbf     d1,.mv_al
        bra.s   .mv_dn
.mv_sh:
        ; Przesuniecie z precyzja 1 piksela przez 32-bit shift!
        moveq   #15,d1
        cmp.w   #78,d4                  ; czy ostatnie slowo w linii?
        beq.s   .mv_ed
.mv_sl: move.l  (a4),d6
        lsl.l   d0,d6
        swap    d6
        move.w  d6,(a1)
        lea     80(a4),a4
        lea     80(a1),a1
        dbf     d1,.mv_sl
        bra.s   .mv_dn
.mv_ed: move.w  (a4),d6
        swap    d6
        clr.w   d6
        lsl.l   d0,d6
        swap    d6
        move.w  d6,(a1)
        lea     80(a4),a4
        lea     80(a1),a1
        dbf     d1,.mv_ed
.mv_dn: movem.l (sp)+,d0-d5
        rts

.ap_step:
        addq.w  #1,d2
        addq.l  #2,a2
        addq.l  #2,a3
        cmp.w   #40,d2
        blo.s   .st_ok
        moveq   #0,d2
        addq.w  #1,d3
        lea     1200(a2),a2
        lea     1200(a3),a3
.st_ok: rts

.ap_align:
        move.l  a0,d0
        btst    #0,d0
        beq.s   .aa_ok
        addq.l  #1,a0
.aa_ok: rts

; ============================================================================
; SILNIK 2: RASTROWY 320x200 @ 25 FPS (R32L, 32 kolory PLANAR + LZ4)
; ============================================================================
run_raster_engine:
        cmp.l   #'R32L',hdr_buf
        bne.w   close_pcm
        move.l  hdr_buf+4,frame_count
        bsr.w   ras_sys_takeover
        tst.l   d0
        beq.w   close_pcm

        bsr.w   setup_paula_stream
        clr.l   hw_vbl_cnt
        clr.l   cur_r32_fidx
        clr.b   exit_armed

.r_loop:
        bsr.w   poll_paula_dma
        move.l  hw_vbl_cnt(pc),d7
        lsr.l   #1,d7                   ; 25 FPS
        cmp.l   frame_count(pc),d7
        bhs.w   ras_shutdown
.r_catch:
        move.l  cur_r32_fidx(pc),d0
        cmp.l   d7,d0
        bhi.s   .r_chk
        bsr.w   r32_next_frame
        tst.l   d0
        bmi.w   ras_shutdown
        addq.l  #1,cur_r32_fidx
        bra.s   .r_catch
.r_chk:
        bsr.w   check_exit_key
        tst.l   d0
        beq.s   .r_loop

ras_shutdown:
        bsr.w   common_sys_restore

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
        move.l  4.w,a6
        jsr     -414(a6)
exit_only:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; ============================================================================
; Wspolny debounce wyjscia (Fire / LMB / ESC) -> d0=1 jesli wyjsc
; ============================================================================
check_exit_key:
        move.b  CIAAPRA,d0
        and.b   #$c0,d0
        cmp.b   #$c0,d0
        bne.s   .ck_nrel
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        beq.s   .ck_nrel
        move.b  #1,exit_armed
        moveq   #0,d0
        rts
.ck_nrel:
        tst.b   exit_armed
        beq.s   .ck_no
        cmp.b   #$c0,d0
        bne.s   .ck_yes
        move.b  $bfec01,d1
        not.b   d1
        ror.b   #1,d1
        cmp.b   #$45,d1
        beq.s   .ck_yes
.ck_no: moveq   #0,d0
        rts
.ck_yes:
        moveq   #1,d0
        rts

; ============================================================================
; Procedury R32L
; ============================================================================
r32_next_frame:
        movem.l d1-d6/a0-a3/a6,-(sp)
        move.l  dos_base(pc),a6
        move.l  fh_data(pc),d1
        move.l  #f_flag,d2
        moveq   #4,d3
        jsr     -42(a6)
        cmp.l   #4,d0
        bne.w   .rf_eof
        move.l  f_flag(pc),d4
        beq.w   .rf_same
        btst    #30,d4
        beq.s   .np
        move.l  fh_data(pc),d1
        move.l  #r_pal_buf,d2
        moveq   #64,d3
        jsr     -42(a6)
        cmp.l   #64,d0
        bne.w   .rf_eof
.np:    move.l  d4,d3
        and.l   #$1fffffff,d3
        move.l  fh_data(pc),d1
        move.l  #lz_comp_buf,d2
        jsr     -42(a6)
        move.l  d4,d3
        and.l   #$1fffffff,d3
        cmp.l   d3,d0
        bne.w   .rf_eof
        btst    #29,d4                  ; bit 29 = XOR delta wzgledem r_disp_ptr!
        bne.s   .do_xor
        move.l  r_draw_ptr(pc),a1
        btst    #31,d4
        beq.s   .dlz
        lea     lz_comp_buf,a0
        move.w  #(RAW_SZ_R32/4)-1,d0
.rcp:   move.l  (a0)+,(a1)+
        dbf     d0,.rcp
        bra.s   .swp
.dlz:   lea     lz_comp_buf,a0
        move.l  d3,d1
        bsr.w   lz4_decompress
        bra.s   .swp
.do_xor:
        ; Dekompresuj roznice XOR do dec_frame_buf (Fast RAM) -> XOR z r_disp_ptr -> r_draw_ptr!
        lea     lz_comp_buf,a0
        lea     dec_frame_buf,a1
        move.l  d3,d1
        bsr.w   lz4_decompress
        lea     dec_frame_buf,a0
        move.l  r_disp_ptr(pc),a2
        move.l  r_draw_ptr(pc),a1
        move.w  #(RAW_SZ_R32/4)-1,d0
.xcp:   move.l  (a0)+,d1
        move.l  (a2)+,d2
        eor.l   d2,d1
        move.l  d1,(a1)+
        dbf     d0,.xcp
.swp:   move.l  r_disp_ptr(pc),d0
        move.l  r_draw_ptr(pc),r_disp_ptr
        move.l  d0,r_draw_ptr
        move.l  r_disp_ptr(pc),a0
        lea     cop_r_bpls,a1
        moveq   #4,d0
.sb:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        lea     BPL_SZ_R32(a0),a0
        dbf     d0,.sb
        btst    #30,d4
        beq.s   .rf_same
        lea     r_pal_buf,a0
        lea     cop_r_pal,a1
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

; ============================================================================
; Wspolny dekoder LZ4 (a0=src, a1=dst, d1=comp_len)
; ============================================================================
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
; Procedury wektorowe (V64P / V64C / V64L / V64Q + op=-2)
; ============================================================================
stream_reset:
        lea     stream_buf,a0
        move.l  a0,sb_pos
        move.l  a0,sb_end
        rts

ensure_bytes:
        movem.l d1-d6/a0-a2/a6,-(sp)
        move.l  d0,d4
        move.l  sb_end(pc),d1
        sub.l   sb_pos(pc),d1
        cmp.l   d4,d1
        bge.w   .eb_ok
        move.l  sb_pos(pc),a0
        lea     stream_buf,a1
        move.l  d1,d2
        beq.s   .eb_rd
.eb_mv: move.b  (a0)+,(a1)+
        subq.l  #1,d2
        bgt.s   .eb_mv
.eb_rd: lea     stream_buf,a0
        move.l  a0,sb_pos
        move.l  d1,d5
        tst.b   is_v64l
        bne.s   .eb_lz4
        move.l  a0,d2
        add.l   d1,d2
        move.l  #STREAM_BUF_SZ,d3
        sub.l   d1,d3
        move.l  fh_data(pc),d1
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        tst.l   d0
        ble.w   .eb_eof
        add.l   d5,d0
        lea     stream_buf,a0
        add.l   d0,a0
        move.l  a0,sb_end
        cmp.l   d4,d0
        blt.w   .eb_eof
        bra.w   .eb_ok
.eb_lz4:
.lz_m:  move.l  fh_data(pc),d1
        move.l  #lz_blk_hdr,d2
        moveq   #8,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        cmp.l   #8,d0
        bne.w   .eb_eof
        move.l  lz_blk_hdr,d3
        beq.w   .eb_eof
        move.l  lz_blk_hdr+4,d6
        tst.l   d3
        bmi.s   .lz_raw
        move.l  fh_data(pc),d1
        move.l  #lz_comp_buf,d2
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        cmp.l   lz_blk_hdr,d0
        bne.w   .eb_eof
        lea     lz_comp_buf,a0
        lea     stream_buf,a1
        add.l   d5,a1
        move.l  d0,d1
        bsr.w   lz4_decompress
        add.l   d6,d5
        bra.s   .lz_chk
.lz_raw:
        and.l   #$7fffffff,d3
        move.l  fh_data(pc),d1
        lea     stream_buf,a0
        add.l   d5,a0
        move.l  a0,d2
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        tst.l   d0
        ble.w   .eb_eof
        add.l   d0,d5
.lz_chk:
        lea     stream_buf,a0
        add.l   d5,a0
        move.l  a0,sb_end
        cmp.l   d4,d5
        bge.s   .eb_ok
        cmp.l   #STREAM_BUF_SZ-65536,d5
        blt.w   .lz_m
        bra.s   .eb_eof
.eb_ok: movem.l (sp)+,d1-d6/a0-a2/a6
        moveq   #1,d0
        rts
.eb_eof:
        movem.l (sp)+,d1-d6/a0-a2/a6
        moveq   #0,d0
        rts

read_next_v64_frame:
        tst.b   is_4bpl
        bne.s   .rf_u32
        moveq   #2,d0
        bsr.w   ensure_bytes
        tst.l   d0
        beq.s   .rf_eof
        move.l  sb_pos(pc),a0
        moveq   #0,d6
        move.w  (a0)+,d6
        move.l  a0,sb_pos
        bra.s   .rf_got
.rf_u32:
        moveq   #4,d0
        bsr.w   ensure_bytes
        tst.l   d0
        beq.s   .rf_eof
        move.l  sb_pos(pc),a0
        move.l  (a0)+,d6
        move.l  a0,sb_pos
.rf_got:
        tst.l   d6
        beq.s   .rf_zero
        move.l  d6,d0
        bsr.w   ensure_bytes
        tst.l   d0
        beq.s   .rf_eof
        move.l  sb_pos(pc),a0
        lea     cur_frame_buf,a1
        move.l  d6,d0
        lsr.l   #1,d0
        subq.l  #1,d0
.rf_cp: move.w  (a0)+,(a1)+
        subq.l  #1,d0
        bpl.s   .rf_cp
        move.l  a0,sb_pos
        move.l  d6,d0
        rts
.rf_zero: moveq #0,d0
        rts
.rf_eof: moveq #-1,d0
        rts

play_stream_frame:
        movem.l d0-d5/a0-a2,-(sp)
        tst.b   is_v64c
        beq.s   .pl
        lea     cur_frame_buf,a0
        lea     dec_frame_buf,a1
        bsr.w   decode_v64c
        lea     dec_frame_buf,a0
.pl:    move.w  (a0)+,d0
        bpl.w   .dp
        cmp.w   #-2,d0
        bne.s   .not_p2
        move.w  (a0)+,cop_v_c0
        move.w  (a0)+,cop_v_c1
        move.w  (a0)+,cop_v_c2
        move.w  (a0)+,cop_v_c3
        bra.s   .pl
.not_p2:
        cmp.w   #-3,d0                  ; op=-3: 60 slow RGB12 -> gradient Coppera!
        bne.s   .not_p3
        lea     cop_v_grad_ptrs(pc),a1
        moveq   #59,d2
.gr_cp: move.l  (a1)+,a2
        move.w  (a0)+,(a2)
        dbf     d2,.gr_cp
        bra.w   .pl
.not_p3:
        cmp.w   #-4,d0                  ; op=-4: pozycja sprita SPR0 (x.u16, y.u16)
        bne.s   .not_p4
        move.w  (a0)+,d2                ; HSTART (9-bit)
        move.w  (a0)+,d3                ; VSTART
        bsr.w   v_set_spr0_pos
        bra.w   .pl
.not_p4:
        cmp.w   #-5,d0                  ; op=-5: paleta (3xu16) + 64B obrazu SPR0 (16x16)
        bne.s   .not_p5
        move.w  (a0)+,cop_v_s1
        move.w  (a0)+,cop_v_s2
        move.w  (a0)+,cop_v_s3
        lea     v_spr0_data+4,a1
        moveq   #15,d2
.s5_cp: move.l  (a0)+,(a1)+
        dbf     d2,.s5_cp
        bra.w   .pl
.not_p5:
        cmp.w   #-6,d0                  ; op=-6: 24-bit paleta AGA (4 x [R,G,B] = 12 B)
        bne.w   .fd
        bsr.w   v_apply_pal24
        bra.w   .pl
.dp:    move.l  a0,a1
        bsr.w   draw_polygon_mode
        moveq   #0,d1
        move.w  (a0)+,d1
        lsl.l   #2,d1
        add.l   d1,a0
        bra.w   .pl
.fd:    movem.l (sp)+,d0-d5/a0-a2
        rts

decode_v64c:
        movem.l d0-d4/a0-a1,-(sp)
.dc_p:  move.b  (a0)+,d0
        lsl.w   #8,d0
        move.b  (a0)+,d0
        move.w  d0,(a1)+
        bpl.s   .dc_c
        cmp.w   #-2,d0
        bne.s   .dc_n2
        moveq   #7,d2
.dc_pl: move.b  (a0)+,(a1)+
        dbf     d2,.dc_pl
        bra.s   .dc_p
.dc_n2: cmp.w   #-3,d0                  ; op=-3: skopiuj 120 B (60 x u16 RGB12) gradientu
        bne.s   .dc_n3
        moveq   #119,d2
.dc_gr: move.b  (a0)+,(a1)+
        dbf     d2,.dc_gr
        bra.s   .dc_p
.dc_n3: cmp.w   #-4,d0                  ; op=-4: skopiuj 4 B pozycji sprita SPR0
        bne.s   .dc_n4
        moveq   #3,d2
.dc_s4: move.b  (a0)+,(a1)+
        dbf     d2,.dc_s4
        bra.s   .dc_p
.dc_n4: cmp.w   #-5,d0                  ; op=-5: skopiuj 70 B (3xu16 col + 64B SPR0 16x16)
        bne.s   .dc_n5
        moveq   #69,d2
.dc_s5: move.b  (a0)+,(a1)+
        dbf     d2,.dc_s5
        bra.s   .dc_p
.dc_n5: cmp.w   #-6,d0                  ; op=-6: skopiuj 12 B palety 24-bit AGA
        bne.s   .dc_d
        moveq   #11,d2
.dc_s6: move.b  (a0)+,(a1)+
        dbf     d2,.dc_s6
        bra.s   .dc_p
.dc_c:  move.b  (a0)+,d1
        lsl.w   #8,d1
        move.b  (a0)+,d1
        move.w  d1,(a1)+
        beq.s   .dc_p
        move.b  (a0)+,d2
        lsl.w   #8,d2
        move.b  (a0)+,d2
        move.b  (a0)+,d3
        lsl.w   #8,d3
        move.b  (a0)+,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        subq.w  #2,d1
        bmi.s   .dc_p
.dc_v:  move.b  (a0)+,d0
        cmp.b   #$80,d0
        beq.s   .dc_a
        ext.w   d0
        add.w   d0,d2
        move.b  (a0)+,d0
        ext.w   d0
        add.w   d0,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.dc_v
        bra.w   .dc_p
.dc_a:  move.b  (a0)+,d2
        lsl.w   #8,d2
        move.b  (a0)+,d2
        move.b  (a0)+,d3
        lsl.w   #8,d3
        move.b  (a0)+,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.dc_v
        bra.w   .dc_p
.dc_d:  movem.l (sp)+,d0-d4/a0-a1
        rts

vec_clear_fast:
        lea     fast_bpl1,a0
        move.w  #2399,d0
        moveq   #0,d1
.c1:    move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.c1
        tst.b   has_bpl2
        beq.s   .nc
        lea     fast_bpl2,a0
        move.w  #2399,d0
.c2:    move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.c2
        move.b  #1,bpl2_dirty
        clr.b   has_bpl2
.nc:    rts

vec_copy_fast_to_bpl:
        ; Poczekaj jesli poprzedni swap czeka na poczatek VBL (zero tearingu!)
.wsw:   tst.b   vbl_swap_pending
        bne.s   .wsw
        lea     fast_bpl1,a0
        move.l  draw_bpl1(pc),a1
        move.w  #2399,d0
.k1:    move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.k1
        tst.b   has_bpl2
        bne.s   .kb2
        tst.b   bpl2_dirty
        beq.s   .kn
        clr.b   bpl2_dirty
.kb2:   lea     fast_bpl2,a0
        move.l  draw_bpl2(pc),a1
        move.w  #2399,d0
.k2:    move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.k2
.kn:    tst.b   is_4bpl
        beq.s   .k_end
        lea     fast_bpl3,a0
        move.l  draw_bpl3(pc),a1
        move.w  #2399,d0
.k3:    move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.k3
        lea     fast_bpl4,a0
        move.l  draw_bpl4(pc),a1
        move.w  #2399,d0
.k4:    move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        move.l  (a0)+,(a1)+
        dbf     d0,.k4
.k_end: rts

vec_swap_bpl:
        ; Zleca atomowa podmiane v_disp_bpl1..4 na poczatku najblizszego VBL!
        move.b  #1,vbl_swap_pending
        rts

; ============================================================================
; Przejecie / oddanie systemu (wspolne!)
; ============================================================================
vec_sys_takeover:
        bsr.w   open_gfx_and_take
        tst.l   d0
        beq.w   .vf
        lea     bpl_shared,a0
        move.l  #76799,d0
.vc:    clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .vc
        move.l  #bpl_shared,v_disp_bpl1
        move.l  #bpl_shared+38400,v_disp_bpl2
        move.l  #bpl_shared+76800,v_disp_bpl3
        move.l  #bpl_shared+115200,v_disp_bpl4
        move.l  #bpl_shared+153600,draw_bpl1
        move.l  #bpl_shared+192000,draw_bpl2
        move.l  #bpl_shared+230400,draw_bpl3
        move.l  #bpl_shared+268800,draw_bpl4
        moveq   #0,d1
        bsr.w   set_vec_cop_planes
        lea     CUSTOM,a5
        bsr.w   v_init_spr_ptrs
        move.w  #$0020,$01dc(a5)        ; BEAMCON0: PAL
        move.w  #$0180,$009c(a5)
        move.l  #vec_copper,$0080(a5)
        move.w  #$83e0,$0096(a5)         ; MASTER+BPL+COP+BLT+SPRITE!
        clr.w   $0088(a5)
        clr.w   $0110(a5)
        move.l  #vbl_vec_server,vbl_int_node+18
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node,a1
        jsr     -168(a6)
        move.b  #1,vbl_srv_on
        moveq   #1,d0
.vf:    rts

ras_sys_takeover:
        bsr.w   open_gfx_and_take
        tst.l   d0
        beq.w   .rf
        lea     bpl_shared,a0
        move.w  #(RAW_SZ_R32*2/4)-1,d0
.rc:    clr.l   (a0)+
        dbf     d0,.rc
        move.l  #bpl_shared,r_disp_ptr
        move.l  #bpl_shared+RAW_SZ_R32,r_draw_ptr
        lea     bpl_shared,a0
        lea     cop_r_bpls,a1
        moveq   #4,d0
.rb:    move.l  a0,d1
        move.w  d1,6(a1)
        swap    d1
        move.w  d1,2(a1)
        addq.l  #8,a1
        lea     BPL_SZ_R32(a0),a0
        dbf     d0,.rb
        lea     CUSTOM,a5
        move.w  #$0020,$01dc(a5)
        move.w  #$0180,$009c(a5)
        move.l  #ras_copper,$0080(a5)
        move.w  #$83c0,$0096(a5)
        clr.w   $0088(a5)
        clr.w   $0110(a5)
        move.l  #vbl_ras_server,vbl_int_node+18
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_int_node,a1
        jsr     -168(a6)
        move.b  #1,vbl_srv_on
        moveq   #1,d0
.rf:    rts

open_gfx_and_take:
        move.l  4.w,a6
        lea     gfx_name(pc),a1
        moveq   #39,d0
        jsr     -552(a6)
        move.l  d0,gfx_base
        beq.s   .ogf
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
        moveq   #1,d0
.ogf:   rts

common_sys_restore:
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

set_vec_cop_planes:
        move.l  v_disp_bpl1(pc),d0
        add.l   d1,d0
        move.w  d0,cop_vb1l
        swap    d0
        move.w  d0,cop_vb1h
        move.l  v_disp_bpl2(pc),d0
        add.l   d1,d0
        move.w  d0,cop_vb2l
        swap    d0
        move.w  d0,cop_vb2h
        move.l  v_disp_bpl3(pc),d0
        add.l   d1,d0
        move.w  d0,cop_vb3l
        swap    d0
        move.w  d0,cop_vb3h
        move.l  v_disp_bpl4(pc),d0
        add.l   d1,d0
        move.w  d0,cop_vb4l
        swap    d0
        move.w  d0,cop_vb4h
        rts

vbl_vec_server:
        movem.l d0-d1,-(sp)
        addq.l  #1,hw_vbl_cnt
        ; Atomowa podmiana buforow dokladnie na poczatku VBL (zero drgan/tearingu!)
        tst.b   vbl_swap_pending
        beq.s   .no_sw
        clr.b   vbl_swap_pending
        move.l  v_disp_bpl1(pc),d0
        move.l  draw_bpl1(pc),v_disp_bpl1
        move.l  d0,draw_bpl1
        move.l  v_disp_bpl2(pc),d0
        move.l  draw_bpl2(pc),v_disp_bpl2
        move.l  d0,draw_bpl2
        move.l  v_disp_bpl3(pc),d0
        move.l  draw_bpl3(pc),v_disp_bpl3
        move.l  d0,draw_bpl3
        move.l  v_disp_bpl4(pc),d0
        move.l  draw_bpl4(pc),v_disp_bpl4
        move.l  d0,draw_bpl4
.no_sw:
        move.l  v_disp_bpl1(pc),d0
        beq.s   .vv_d
        moveq   #0,d1
        btst    #7,CUSTOM+$004
        bne.s   .vv_e
        moveq   #80,d1
.vv_e:  bsr.w   set_vec_cop_planes
.vv_d:  movem.l (sp)+,d0-d1
        moveq   #0,d0
        rts

vbl_ras_server:
        addq.l  #1,hw_vbl_cnt
        moveq   #0,d0
        rts

; ============================================================================
; Paula DMA: 14-bit 28150 Hz (.p14: AUD0+3=L, AUD1+2=P, vol=64+1) lub 8-bit 14075 Hz (.pcm)
; ============================================================================
setup_paula_stream:
        movem.l d0-d1/a0-a2/a5,-(sp)
        tst.b   is_p14
        bne.w   .sp_14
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
        moveq   #3,d1
.w_s8:  move.b  $6(a5),d0
.w_s8b: cmp.b   $6(a5),d0
        beq.s   .w_s8b
        dbf     d1,.w_s8
        move.w  #$0180,INTREQ(a5)
        move.l  #aud_buf_1,AUD0LCH(a5)  ; zakolejkuj Buf 1 jako nastepny po Buf 0!
        move.l  #aud_buf_1,AUD1LCH(a5)
        move.w  #0,pcm_buf_idx          ; nastepny IRQ zwolni Buf 0 (do wypelnienia!)
        movem.l (sp)+,d0-d1/a0-a2/a5
        rts
.sp_14:
        lea     aud_buf_0,a1
        lea     aud_lo_0,a2
        bsr.w   read_p14_chunk
        lea     aud_buf_1,a1
        lea     aud_lo_1,a2
        bsr.w   read_p14_chunk
        lea     CUSTOM,a5
        move.w  #$000f,DMACON(a5)
        move.w  #$0180,INTREQ(a5)
        ; L: AUD0 (hi, vol=64) + AUD3 (lo, vol=1) @ 28150 Hz
        move.l  #aud_buf_0,AUD0LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD0LEN(a5)
        move.w  #AUDIO_PER_14,AUD0PER(a5)
        move.w  #64,AUD0VOL(a5)
        move.l  #aud_lo_0,AUD3LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD3LEN(a5)
        move.w  #AUDIO_PER_14,AUD3PER(a5)
        move.w  #1,AUD3VOL(a5)
        ; P: AUD1 (hi, vol=64) + AUD2 (lo, vol=1) @ 28150 Hz
        move.l  #aud_buf_0,AUD1LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD1LEN(a5)
        move.w  #AUDIO_PER_14,AUD1PER(a5)
        move.w  #64,AUD1VOL(a5)
        move.l  #aud_lo_0,AUD2LCH(a5)
        move.w  #(AUDIO_BUF_SIZE/2),AUD2LEN(a5)
        move.w  #AUDIO_PER_14,AUD2PER(a5)
        move.w  #1,AUD2VOL(a5)
        move.w  #$820f,DMACON(a5)       ; uruchom AUD0..AUD3 w lockstepie!
        moveq   #3,d1
.w_s14: move.b  $6(a5),d0
.w_s14b: cmp.b  $6(a5),d0
        beq.s   .w_s14b
        dbf     d1,.w_s14
        move.w  #$0180,INTREQ(a5)
        move.l  #aud_buf_1,AUD0LCH(a5)  ; zakolejkuj Buf 1 jako nastepny po Buf 0!
        move.l  #aud_buf_1,AUD1LCH(a5)
        move.l  #aud_lo_1,AUD2LCH(a5)
        move.l  #aud_lo_1,AUD3LCH(a5)
        move.w  #0,pcm_buf_idx          ; nastepny IRQ zwolni Buf 0 (do wypelnienia!)
        movem.l (sp)+,d0-d1/a0-a2/a5
        rts

poll_paula_dma:
        movem.l d0-d1/a0-a2/a5,-(sp)
        lea     CUSTOM,a5
        move.w  INTREQR(a5),d0
        btst    #7,d0
        beq.s   .ns
        move.w  #$0180,INTREQ(a5)
        tst.b   is_p14
        bne.s   .pp_14
        move.w  pcm_buf_idx(pc),d0
        beq.s   .u0
        ; Buf 1 wlasnie skonczyl -> zakolejkuj Buf 0 (wczesniej juz gotowy!), nadpisz Buf 1!
        move.l  #aud_buf_0,AUD0LCH(a5)
        move.l  #aud_buf_0,AUD1LCH(a5)
        lea     aud_buf_1,a1
        clr.w   pcm_buf_idx
        bra.s   .go
.u0:    ; Buf 0 wlasnie skonczyl -> zakolejkuj Buf 1 (wczesniej juz gotowy!), nadpisz Buf 0!
        move.l  #aud_buf_1,AUD0LCH(a5)
        move.l  #aud_buf_1,AUD1LCH(a5)
        lea     aud_buf_0,a1
        move.w  #1,pcm_buf_idx
.go:    bsr.w   read_pcm_chunk
.ns:    movem.l (sp)+,d0-d1/a0-a2/a5
        rts
.pp_14:
        move.w  pcm_buf_idx(pc),d0
        beq.s   .u14_0
        move.l  #aud_buf_0,AUD0LCH(a5)
        move.l  #aud_buf_0,AUD1LCH(a5)
        move.l  #aud_lo_0,AUD2LCH(a5)
        move.l  #aud_lo_0,AUD3LCH(a5)
        lea     aud_buf_1,a1
        lea     aud_lo_1,a2
        clr.w   pcm_buf_idx
        bra.s   .go14
.u14_0: move.l  #aud_buf_1,AUD0LCH(a5)
        move.l  #aud_buf_1,AUD1LCH(a5)
        move.l  #aud_lo_1,AUD2LCH(a5)
        move.l  #aud_lo_1,AUD3LCH(a5)
        lea     aud_buf_0,a1
        lea     aud_lo_0,a2
        move.w  #1,pcm_buf_idx
.go14:  bsr.s   read_p14_chunk
        movem.l (sp)+,d0-d1/a0-a2/a5
        rts

; Czyta AUDIO_BUF_SIZE probek s16be -> hi (a1: signed 8-bit) + lo (a2: 6-bit >>2)
read_p14_chunk:
        movem.l d0-d4/a0-a3/a6,-(sp)
        move.l  a1,a3                   ; hi ptr
        move.l  fh_pcm(pc),d1
        beq.s   .p14z
        move.l  #p14_raw_buf,d2
        move.l  #(AUDIO_BUF_SIZE*2),d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        tst.l   d0
        ble.s   .p14z
        lsr.l   #1,d0                   ; liczba probek 16-bit
        lea     p14_raw_buf,a0
        move.l  d0,d4
        subq.l  #1,d4
.p14l:  move.w  (a0)+,d1                ; signed 16-bit BE
        move.w  d1,d2
        asr.w   #8,d2                   ; hi = gorne 8 bitow signed
        move.b  d2,(a3)+
        asl.w   #8,d2
        sub.w   d2,d1                   ; reszta (0..255 lub -256..0)
        asr.w   #2,d1                   ; lo = dolne 6 bitow (vol=1)
        move.b  d1,(a2)+
        subq.l  #1,d4
        bpl.s   .p14l
        ; Uzupelnij reszte zerami jesli EOF
        move.l  #AUDIO_BUF_SIZE,d1
        sub.l   d0,d1
        ble.s   .p14d
        subq.l  #1,d1
.p14p:  clr.b   (a3)+
        clr.b   (a2)+
        subq.l  #1,d1
        bpl.s   .p14p
        bra.s   .p14d
.p14z:  move.w  #(AUDIO_BUF_SIZE/4)-1,d0
.p14zz: clr.l   (a3)+
        clr.l   (a2)+
        dbf     d0,.p14zz
.p14d:  movem.l (sp)+,d0-d4/a0-a3/a6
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

; Buduje 60-paskowy gradient Coppera w vec_copper dla V64G i zapisuje
; wskazniki na kazdy kolor do cop_v_grad_ptrs (szybkie uaktualnienie op=-3!)
init_vec_copper_grad:
        movem.l d0-d2/a0-a1,-(sp)
        lea     cop_v_end,a0
        lea     cop_v_grad_ptrs(pc),a1
        move.w  #$2c,d0
        moveq   #0,d2                   ; did_wrap
        moveq   #59,d1
.ig_lp: cmp.w   #$100,d0
        blo.s   .ig_nw
        tst.w   d2
        bne.s   .ig_nw
        move.l  #$ffdffffe,(a0)+
        moveq   #1,d2
.ig_nw: move.w  d0,-(sp)
        and.w   #$00ff,d0
        lsl.w   #8,d0
        or.w    #$0007,d0
        move.w  d0,(a0)+
        move.w  #$fffe,(a0)+
        move.w  #$0180,(a0)+            ; COLOR00
        move.l  a0,(a1)+                ; zapisz adres wartosci RGB12!
        move.w  #$0000,(a0)+
        move.w  (sp)+,d0
        addq.w  #4,d0
        dbf     d1,.ig_lp
        move.l  #$fffffffe,(a0)+
        movem.l (sp)+,d0-d2/a0-a1
        rts

        cnop    0,4
cop_v_grad_ptrs: ds.l 60

; Ustawia wskazniki SPR0 -> v_spr0_data, SPR1..7 -> v_spr_empty
v_init_spr_ptrs:
        movem.l d0/d7/a0,-(sp)
        lea     cop_v_spr_ptrs,a0
        move.l  #v_spr0_data,d0
        move.w  d0,6(a0)
        swap    d0
        move.w  d0,2(a0)
        addq.l  #8,a0
        moveq   #6,d7
.is_l:  move.l  #v_spr_empty,d0
        move.w  d0,6(a0)
        swap    d0
        move.w  d0,2(a0)
        addq.l  #8,a0
        dbf     d7,.is_l
        movem.l (sp)+,d0/d7/a0
        rts

; Pozycja sprita SPR0: d2 = HSTART (9-bit), d3 = VSTART
v_set_spr0_pos:
        movem.l d0-d5/a1,-(sp)
        lea     v_spr0_data,a1
        move.w  d3,d0
        move.w  d3,d1
        add.w   #16,d1                  ; VSTOP (wysokosc 16 linii)
        move.w  d2,d4
        move.w  d0,d5
        lsl.w   #8,d5
        lsr.w   #1,d4
        or.w    d4,d5
        move.w  d5,(a1)
        move.w  d1,d5
        lsl.w   #8,d5
        btst    #8,d0
        beq.s   .sp1
        bset    #2,d5
.sp1:   btst    #8,d1
        beq.s   .sp2
        bset    #1,d5
.sp2:   btst    #0,d2
        beq.s   .sp3
        bset    #0,d5
.sp3:   move.w  d5,2(a1)
        movem.l (sp)+,d0-d5/a1
        rts

; Zapisuje 4 kolory 24-bit RGB (12 B w [a0]) do COLOR0..3 AGA (BPLCON3 LOCT=0/1)
v_apply_pal24:
        movem.l d0-d3/a1-a3,-(sp)
        lea     $dff000,a2
        move.l  a0,a3                   ; zachowaj start 12 B dla Pass 1
        ; Pass 0: wysokie nibble (LOCT = 0) -> cop_v_c0..c3 i $DFF180..186
        move.w  #$0000,$106(a2)
        lea     cop_v_c0,a1
        moveq   #3,d0
.p24h:  moveq   #0,d1
        moveq   #0,d2
        move.b  (a0)+,d1                ; R
        lsr.b   #4,d1
        lsl.w   #8,d1
        move.b  (a0)+,d2                ; G
        and.b   #$f0,d2
        or.w    d2,d1
        move.b  (a0)+,d2                ; B
        lsr.b   #4,d2
        or.w    d2,d1
        move.w  d1,(a1)
        addq.l  #4,a1                   ; nastepny kolor w Copperze
        dbf     d0,.p24h
        ; Pass 1: niskie nibble (LOCT = 1 = $0200) -> $DFF180..186
        move.w  #$0200,$106(a2)
        lea     $180(a2),a1
        moveq   #3,d0
.p24l:  moveq   #0,d1
        moveq   #0,d2
        move.b  (a3)+,d1                ; R
        and.b   #$0f,d1
        lsl.w   #8,d1
        move.b  (a3)+,d2                ; G
        and.b   #$0f,d2
        lsl.w   #4,d2
        or.w    d2,d1
        move.b  (a3)+,d2                ; B
        and.b   #$0f,d2
        or.w    d2,d1
        move.w  d1,(a1)+
        dbf     d0,.p24l
        move.w  #$0000,$106(a2)
        movem.l (sp)+,d0-d3/a1-a3
        rts

build_paths:
        move.l  arg_ptr(pc),a0
        move.l  arg_len(pc),d0
        ble.w   .bf
        lea     path_v64,a1
        lea     path_r32,a2
        lea     path_pcm,a3
        lea     path_p14,a4
.sk:    tst.l   d0
        ble.w   .bf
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
        move.b  d1,(a3)+
        move.b  d1,(a4)+
        subq.l  #1,d0
        bgt.s   .cp
.en:    move.b  #'.',(a1)+
        move.b  #'v',(a1)+
        move.b  #'6',(a1)+
        move.b  #'4',(a1)+
        clr.b   (a1)
        move.b  #'.',(a2)+
        move.b  #'r',(a2)+
        move.b  #'3',(a2)+
        move.b  #'2',(a2)+
        clr.b   (a2)
        move.b  #'.',(a3)+
        move.b  #'p',(a3)+
        move.b  #'c',(a3)+
        move.b  #'m',(a3)+
        clr.b   (a3)
        move.b  #'.',(a4)+
        move.b  #'p',(a4)+
        move.b  #'1',(a4)+
        move.b  #'4',(a4)+
        clr.b   (a4)
        moveq   #1,d0
        rts
.bf:    moveq   #0,d0
        rts

        include "vec_raster_640p.i"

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
stream_fidx:   dc.l 0
target_frame:  dc.l 0
cur_r32_fidx:  dc.l 0
f_flag:        dc.l 0
sb_pos:        dc.l 0
sb_end:        dc.l 0
lz_blk_hdr:    dc.l 0,0
v_disp_bpl1:   dc.l 0
v_disp_bpl2:   dc.l 0
v_disp_bpl3:   dc.l 0
v_disp_bpl4:   dc.l 0
draw_bpl1:     dc.l 0
draw_bpl2:     dc.l 0
draw_bpl3:     dc.l 0
draw_bpl4:     dc.l 0
r_disp_ptr:    dc.l 0
r_draw_ptr:    dc.l 0
pcm_buf_idx:   dc.w 0
v_pal_buf:     dc.w 0,0,0,0
play_mode:     dc.b 0
exit_armed:    dc.b 0
vbl_srv_on:    dc.b 0
is_v64c:       dc.b 0
is_v64l:       dc.b 0
is_v64q:       dc.b 0
is_4bpl:       dc.b 0
is_p14:        dc.b 0
vbl_swap_pending: dc.b 0
has_bpl2:      dc.b 0
bpl2_dirty:    dc.b 0
        cnop    0,2
bbox_x1:       dc.w 0
bbox_x2:       dc.w 0
bbox_y1:       dc.w 0
bbox_y2:       dc.w 0
cur_frame:     dc.w 0
vec_frame_table: dc.l 0
umf_rect_poly: ds.w 10
gmc_dx:        dc.w 0
gmc_dy:        dc.w 0
        cnop    0,4
vbl_int_node:
        dc.l    0,0
        dc.b    2,0
        dc.l    vbl_name
        dc.l    0
        dc.l    vbl_vec_server
dos_name:      dc.b "dos.library",0
gfx_name:      dc.b "graphics.library",0
vbl_name:      dc.b "UniPlay_VBL",0
hdr_buf:       ds.b 16
r_pal_buf:     ds.w 32
path_v64:      ds.b 128
path_r32:      ds.b 128
path_pcm:      ds.b 128
path_p14:      ds.b 128

        section chip_cop,data_c
        cnop    0,8
vec_copper:
        dc.w    $0100
cop_v_bplcon0:
        dc.w    $a205                   ; 2 bpl, HIRES, LACE, PAL (dynamiczne!)
        dc.w    $0102,$0000
        dc.w    $0104,$0000             ; BPLCON2: sprity SPR0..7 NAD bitplanami!
        dc.w    $0106,$0000
        dc.w    $01fc,$0003
        dc.w    $008e,$2c81
        dc.w    $0090,$1cc1
        dc.w    $0092,$0038
        dc.w    $0094,$00c0
        dc.w    $0108,$0050
        dc.w    $010a,$0050
        dc.w    $0180
cop_v_c0: dc.w  $0eee
        dc.w    $0182
cop_v_c1: dc.w  $0111
        dc.w    $0184
cop_v_c2: dc.w  $0e11
        dc.w    $0186
cop_v_c3: dc.w  $0e11
        dc.w    $0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0
        dc.w    $0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0200             ; BPLCON3: LOCT=1 (dolne 4 bity 24-bit RGB!)
        dc.w    $0180
cop_v_c0_lo:
        dc.w    0
        dc.w    $0182,0,$0184,0,$0186,0
        dc.w    $0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0
        dc.w    $0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $0106,$0000             ; BPLCON3: powrot do LOCT=0
        dc.w    $01a2
cop_v_s1: dc.w  $0ff0
        dc.w    $01a4
cop_v_s2: dc.w  $0f60
        dc.w    $01a6
cop_v_s3: dc.w  $0fff
cop_v_spr_ptrs:
        dc.w    $0120,0,$0122,0
        dc.w    $0124,0,$0126,0
        dc.w    $0128,0,$012a,0
        dc.w    $012c,0,$012e,0
        dc.w    $0130,0,$0132,0
        dc.w    $0134,0,$0136,0
        dc.w    $0138,0,$013a,0
        dc.w    $013c,0,$013e,0
        dc.w    $00e0
cop_vb1h: dc.w  0
        dc.w    $00e2
cop_vb1l: dc.w  0
        dc.w    $00e4
cop_vb2h: dc.w  0
        dc.w    $00e6
cop_vb2l: dc.w  0
        dc.w    $00e8
cop_vb3h: dc.w  0
        dc.w    $00ea
cop_vb3l: dc.w  0
        dc.w    $00ec
cop_vb4h: dc.w  0
        dc.w    $00ee
cop_vb4l: dc.w  0
cop_v_end:
        dc.w    $ffff,$fffe             ; dla V64G nadpisywane przez init_vec_copper_grad!
        ds.l    124                     ; 60 x (WAIT + MOVE COLOR0) + wrap + END

        cnop    0,8
v_spr0_data:
        dc.w    $0000,$0000             ; SPR0POS / SPR0CTL (domyslnie ukryty)
        ds.l    16                      ; obraz 16x16 (64 B)
        dc.w    $0000,$0000             ; terminator sprita
v_spr_empty:
        dc.w    $0000,$0000

        cnop    0,8
ras_copper:
        dc.w    $0100,$5200             ; 5 bpl (32 kol.), LORES (bez przeplotu!)
        dc.w    $0102,$0000
        dc.w    $0104,$0000             ; BPLCON2: sprity SPR0..7 NAD bitplanami!
        dc.w    $0106,$0000
        dc.w    $01fc,$0000
        dc.w    $008e,$4481
        dc.w    $0090,$0cc1
        dc.w    $0092,$0038
        dc.w    $0094,$00d0
        dc.w    $0108,$0000
        dc.w    $010a,$0000
cop_r_bpls:
        dc.w    $00e0,0,$00e2,0
        dc.w    $00e4,0,$00e6,0
        dc.w    $00e8,0,$00ea,0
        dc.w    $00ec,0,$00ee,0
        dc.w    $00f0,0,$00f2,0
cop_r_pal:
        dc.w    $0180,0,$0182,0,$0184,0,$0186,0,$0188,0,$018a,0,$018c,0,$018e,0
        dc.w    $0190,0,$0192,0,$0194,0,$0196,0,$0198,0,$019a,0,$019c,0,$019e,0
        dc.w    $01a0,0,$01a2,0,$01a4,0,$01a6,0,$01a8,0,$01aa,0,$01ac,0,$01ae,0
        dc.w    $01b0,0,$01b2,0,$01b4,0,$01b6,0,$01b8,0,$01ba,0,$01bc,0,$01be,0
        dc.w    $ffff,$fffe

        section chip_bpl,bss_c
        cnop    0,8
bpl_shared: ds.b 307200                 ; wystarcza dla 2x4x38400 (4 bpl 640x480) i 2x40000 (ras)!

        section audio_chip,bss_c
        cnop    0,8
aud_buf_0: ds.b AUDIO_BUF_SIZE
aud_buf_1: ds.b AUDIO_BUF_SIZE
aud_lo_0:  ds.b AUDIO_BUF_SIZE
aud_lo_1:  ds.b AUDIO_BUF_SIZE

        section vec_fast,bss_p
        cnop    0,4
stream_buf:    ds.b STREAM_BUF_SZ
lz_comp_buf:   ds.b 72000
cur_frame_buf: ds.b 192000
dec_frame_buf: ds.b 65536
edge_buf:      ds.b 38400
fast_bpl1:     ds.b 38400
fast_bpl2:     ds.b 38400
fast_bpl3:     ds.b 38400
fast_bpl4:     ds.b 38400
axv_ref1:      ds.b 38400
axv_ref2:      ds.b 38400
axv_ref3:      ds.b 38400
axv_ref4:      ds.b 38400
vq_codebook:   ds.b 8192
p14_raw_buf:   ds.b AUDIO_BUF_SIZE*2
fill_lut:      ds.l 131072
        end
