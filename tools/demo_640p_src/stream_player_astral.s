; ============================================================================
; stream_player_astral.s - Streamingowy odtwarzacz wektorowy 640x480 @ 50 FPS
; Tryb: Astral Frontier v2.0.9 (PAL HIRES LACE + LOF, BEAMCON0=$0020)
; Audio: 28150 Hz signed 8-bit PCM streaming z dysku (podwojny bufor 2x16KB)
; Wektory: .v64 sekwencyjny strumien z dysku (bufor 128KB, zero limitu RAM!)
; Wywolanie CLI: STREAM_PLAY <nazwa_bazowa_bez_rozszerzenia>
;   np. STREAM_PLAY DH0:badapple   -> otwiera DH0:badapple.v64 i DH0:badapple.pcm
; ============================================================================

        machine 68020
        section code,code

AUD0LCH        equ $0a0
AUD0LEN        equ $0a4
AUD0PER        equ $0a6
AUD0VOL        equ $0a8
AUD1LCH        equ $0b0
AUD1LEN        equ $0b4
AUD1PER        equ $0b6
AUD1VOL        equ $0b8

AUDIO_BUF_SIZE equ 8192                 ; 0.58 s @ 14075 Hz!
AUDIO_PER      equ 252                  ; 3546895 / 252 = 14075 Hz
AUDIO_HZ       equ 14075
STREAM_BUF_SZ  equ 131072               ; 128 KB (resztka + blok 64 KB LZ4!)

start:
        ; Zachowaj argument CLI (a0=ptr, d0=len) przed movem
        move.l  a0,arg_ptr
        move.l  d0,arg_len
        movem.l d0-a6,-(sp)

        ; 1. Otworz dos.library
        move.l  4.w,a6
        lea     dos_name(pc),a1
        moveq   #36,d0
        jsr     -552(a6)                ; OpenLibrary("dos.library", 36)
        move.l  d0,dos_base
        beq.w   exit_only

        ; 2. Zbuduj sciezki <base>.v64 i <base>.pcm
        bsr.w   build_paths
        tst.l   d0
        beq.w   close_dos

        ; 3. Otworz plik wektorowy .v64
        move.l  dos_base(pc),a6
        move.l  #path_v64,d1
        move.l  #1005,d2                ; MODE_OLDFILE
        jsr     -30(a6)                 ; Open()
        move.l  d0,fh_v64
        beq.w   close_dos

        ; Odczytaj 16-bajtowy naglowek V64P lub skompresowany V64C
        move.l  fh_v64(pc),d1
        move.l  #v64_hdr,d2
        moveq   #16,d3
        jsr     -42(a6)                 ; Read()
        cmp.l   #16,d0
        bne.w   close_v64
        clr.b   is_v64c
        clr.b   is_v64l
        clr.b   is_v64q
        cmp.l   #'V64P',v64_hdr
        beq.s   .hdr_ok
        cmp.l   #'V64C',v64_hdr
        beq.s   .hdr_c
        cmp.l   #'V64L',v64_hdr
        beq.s   .hdr_l
        cmp.l   #'V64Q',v64_hdr
        bne.w   close_v64
        move.b  #1,is_v64q
.hdr_l: move.b  #1,is_v64l
.hdr_c: move.b  #1,is_v64c
.hdr_ok:
        move.l  v64_hdr+4,frame_count
        move.l  v64_hdr+8,audio_hz
        bne.s   .hz_ok
        move.l  #AUDIO_HZ,audio_hz
.hz_ok:

        ; 4. Otworz plik audio .pcm (opcjonalnie, jesli brak -> cisza)
        move.l  #path_pcm,d1
        move.l  #1005,d2
        jsr     -30(a6)                 ; Open()
        move.l  d0,fh_pcm

        ; 5. Przejmij ekran AGA (dokladnie tryb Astral Frontier v2.0.9!)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   close_pcm

        ; Opcjonalna 4-kolorowa paleta AGA dla formatu V64Q (8 B RGB12 po naglowku 16B)
        tst.b   is_v64q
        beq.s   .no_pal
        move.l  dos_base(pc),a6
        move.l  fh_v64(pc),d1
        move.l  #v64_pal,d2
        moveq   #8,d3
        jsr     -42(a6)                 ; Read()
        cmp.l   #8,d0
        bne.s   .no_pal
        lea     v64_pal(pc),a0
        move.w  (a0)+,cop_c0
        move.w  (a0)+,cop_c1
        move.w  (a0)+,cop_c2
        move.w  (a0)+,cop_c3
.no_pal:

        bsr.w   init_fill_lut
        bsr.w   stream_reset
        bsr.w   setup_paula_stream
        clr.l   pcm_played
        clr.l   hw_vbl_cnt
        clr.l   vbl_tick
        clr.l   stream_frame_idx
        clr.l   target_frame
        clr.b   has_bpl2
        clr.b   bpl2_dirty
        clr.b   exit_armed

mainloop:
        bsr.w   poll_paula_dma

        ; Wylicz docelowa klatke PLYNNIE ze sprzetowego zegara 50 Hz PAL (hw_vbl_cnt)!
        ; ZERO skokow co 0.58 s (wczesniej pcm_played skakalo o +29 klatek naraz!)
        move.l  hw_vbl_cnt(pc),d0
        cmp.l   frame_count(pc),d0
        blo.s   .f_in_range
        ; Koniec dema -> wyjdz czysto do wybierałki DEMO_MENU!
        bra.w   shutdown
.f_in_range:
        move.l  d0,target_frame

        ; Dogon wszystkie brakujace klatki sekwencyjnie ze strumienia .v64
.catch_up:
        move.l  stream_frame_idx(pc),d0
        cmp.l   target_frame(pc),d0
        bhi.s   .caught_up
        bsr.w   read_next_v64_frame
        tst.l   d0
        bmi.w   shutdown                ; EOF / blad odczytu
        beq.s   .no_redraw              ; frame_len == 0 (klatka identyczna!)
        ; Przerysuj tylko ostatnia potrzebna klatke (jesli nadrabiamy kilka naraz!)
        move.l  stream_frame_idx(pc),d1
        cmp.l   target_frame(pc),d1
        blo.s   .no_redraw
        bsr.w   clear_fast_buffers
        lea     cur_frame_buf,a0
        bsr.w   play_stream_frame
        bsr.w   copy_fast_to_chip
        move.b  #1,swap_ready
.no_redraw:
        addq.l  #1,stream_frame_idx
        bra.s   .catch_up
.caught_up:

        bsr.w   wait_vbl

        ; Uzbroj wyjscie dopiero gdy uzytkownik pusci przycisk po starcie z menu!
        tst.b   exit_armed
        bne.s   .chk_exit
        btst    #6,CIAAPRA
        beq.w   mainloop
        btst    #7,CIAAPRA
        beq.w   mainloop
        cmp.b   #$75,$bfec01
        beq.w   mainloop
        move.b  #1,exit_armed
        bra.w   mainloop
.chk_exit:
        btst    #6,CIAAPRA
        beq.s   shutdown
        btst    #7,CIAAPRA
        beq.s   shutdown
        cmp.b   #$75,$bfec01
        bne.w   mainloop

shutdown:
        bsr.w   sys_restore
close_pcm:
        move.l  fh_pcm(pc),d1
        beq.s   close_v64
        move.l  dos_base(pc),a6
        jsr     -36(a6)                 ; Close()
        clr.l   fh_pcm
close_v64:
        move.l  fh_v64(pc),d1
        beq.s   close_dos
        move.l  dos_base(pc),a6
        jsr     -36(a6)
        clr.l   fh_v64
close_dos:
        move.l  dos_base(pc),d0
        beq.s   exit_only
        move.l  d0,a1
        move.l  4.w,a6
        jsr     -414(a6)                ; CloseLibrary()
        clr.l   dos_base
exit_only:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; ----------------------------------------------------------------------------
; build_paths - kopiuje argument CLI i dokleja ".v64" oraz ".pcm"
; ----------------------------------------------------------------------------
build_paths:
        move.l  arg_ptr(pc),a0
        move.l  arg_len(pc),d0
        beq.s   .bp_fail
        lea     path_v64,a1
        lea     path_pcm,a2
        ; Pomin poczatkowe spacje
.sk:    tst.l   d0
        ble.s   .bp_fail
        cmp.b   #' ',(a0)
        bne.s   .cp
        addq.l  #1,a0
        subq.l  #1,d0
        bra.s   .sk
.cp:    move.b  (a0)+,d1
        beq.s   .end
        cmp.b   #10,d1
        beq.s   .end
        cmp.b   #13,d1
        beq.s   .end
        cmp.b   #' ',d1
        beq.s   .end
        move.b  d1,(a1)+
        move.b  d1,(a2)+
        subq.l  #1,d0
        bgt.s   .cp
.end:   move.b  #'.',(a1)+
        move.b  #'v',(a1)+
        move.b  #'6',(a1)+
        move.b  #'4',(a1)+
        clr.b   (a1)
        move.b  #'.',(a2)+
        move.b  #'p',(a2)+
        move.b  #'c',(a2)+
        move.b  #'m',(a2)+
        clr.b   (a2)
        moveq   #1,d0
        rts
.bp_fail:
        moveq   #0,d0
        rts

; ----------------------------------------------------------------------------
; stream_reset / read_next_v64_frame - sekwencyjny odczyt z bufora 128 KB
; Zwraca d0: >0 dlugosc klatki w cur_frame_buf, 0 = pusta/identyczna, -1 = EOF
; ----------------------------------------------------------------------------
stream_reset:
        lea     stream_buf,a0
        move.l  a0,sb_pos
        move.l  a0,sb_end
        rts

; Gwarantuje co najmniej d0 bajtow w stream_buf (od sb_pos)
ensure_bytes:
        movem.l d1-d6/a0-a2/a6,-(sp)
        move.l  d0,d4
        move.l  sb_end(pc),d1
        sub.l   sb_pos(pc),d1           ; dostepne bajty
        cmp.l   d4,d1
        bge.w   .eb_ok
        ; Przesun pozostale bajty na poczatek stream_buf
        move.l  sb_pos(pc),a0
        lea     stream_buf,a1
        move.l  d1,d2
        beq.s   .eb_rd
.eb_mv: move.b  (a0)+,(a1)+
        subq.l  #1,d2
        bgt.s   .eb_mv
.eb_rd: lea     stream_buf,a0
        move.l  a0,sb_pos
        move.l  d1,d5                   ; d5 = pozostale bajty
        tst.b   is_v64l
        bne.s   .eb_lz4

        move.l  a0,d2
        add.l   d1,d2
        move.l  #STREAM_BUF_SZ,d3
        sub.l   d1,d3
        move.l  fh_v64(pc),d1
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
        ; Odczytaj kolejny skompresowany blok V64L (comp_sz.l, raw_sz.l)
.lz_more:
        move.l  fh_v64(pc),d1
        move.l  #lz_blk_hdr,d2
        moveq   #8,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        cmp.l   #8,d0
        bne.s   .eb_eof
        move.l  lz_blk_hdr,d3           ; comp_sz
        beq.s   .eb_eof                 ; 0 = EOF
        move.l  lz_blk_hdr+4,d6         ; raw_sz
        tst.l   d3
        bmi.s   .lz_raw
        ; Skompresowany blok LZ4 -> lz_comp_buf -> lz4_decompress
        move.l  fh_v64(pc),d1
        move.l  #lz_comp_buf,d2
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        cmp.l   lz_blk_hdr,d0
        bne.s   .eb_eof
        lea     lz_comp_buf,a0
        lea     stream_buf,a1
        add.l   d5,a1                   ; cel = stream_buf + pozostale
        move.l  d0,d1                   ; comp_len
        bsr.w   lz4_decompress
        add.l   d6,d5                   ; nowe dostepne = pozostale + raw_sz
        bra.s   .lz_chk
.lz_raw:
        and.l   #$7fffffff,d3
        move.l  fh_v64(pc),d1
        lea     stream_buf,a0
        add.l   d5,a0
        move.l  a0,d2
        move.l  dos_base(pc),a6
        jsr     -42(a6)
        cmp.l   d3,d0
        bne.s   .eb_eof
        add.l   d0,d5
.lz_chk:
        cmp.l   d4,d5
        blt.s   .lz_more                ; jeszcze za malo na klatke -> nastepny blok!
        lea     stream_buf,a0
        add.l   d5,a0
        move.l  a0,sb_end
.eb_ok: movem.l (sp)+,d1-d6/a0-a2/a6
        moveq   #1,d0
        rts
.eb_eof:
        movem.l (sp)+,d1-d6/a0-a2/a6
        moveq   #0,d0
        rts

; ----------------------------------------------------------------------------
; lz4_decompress - Czysty dekoder bloku LZ4 dla MC68020/040/060
; Wejscie: a0 = zrodlo LZ4, d1.l = comp_len, a1 = cel
; ----------------------------------------------------------------------------
lz4_decompress:
        movem.l d0-d3/a0-a3,-(sp)
        lea     (a0,d1.l),a2            ; a2 = koniec zrodla
.lz_tok:
        cmp.l   a2,a0
        bhs.s   .lz_dn
        moveq   #0,d0
        move.b  (a0)+,d0                ; token
        move.l  d0,d2
        lsr.w   #4,d2                   ; literal len
        beq.s   .lz_mat
        cmp.w   #15,d2
        bne.s   .lz_lcp
.lz_ll: moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .lz_ll
.lz_lcp:
        subq.l  #1,d2
.lz_l1: move.b  (a0)+,(a1)+
        subq.l  #1,d2
        bpl.s   .lz_l1
.lz_mat:
        cmp.l   a2,a0
        bhs.s   .lz_dn
        moveq   #0,d3
        move.b  (a0)+,d3                ; offset LE low
        moveq   #0,d2
        move.b  (a0)+,d2                ; offset LE high
        lsl.w   #8,d2
        or.w    d2,d3
        move.l  a1,a3
        sub.l   d3,a3                   ; a3 = zrodlo dopasowania
        moveq   #15,d2
        and.l   d0,d2                   ; match len - 4
        cmp.w   #15,d2
        bne.s   .lz_m4
.lz_ml: moveq   #0,d3
        move.b  (a0)+,d3
        add.l   d3,d2
        cmp.b   #255,d3
        beq.s   .lz_ml
.lz_m4: addq.l  #3,d2                   ; match len - 1 (dla subq/bpl)
.lz_m1: move.b  (a3)+,(a1)+
        subq.l  #1,d2
        bpl.s   .lz_m1
        bra.s   .lz_tok
.lz_dn: movem.l (sp)+,d0-d3/a0-a3
        rts

read_next_v64_frame:
        moveq   #2,d0
        bsr.w   ensure_bytes
        tst.l   d0
        beq.s   .rf_eof
        move.l  sb_pos(pc),a0
        moveq   #0,d6
        move.w  (a0)+,d6                ; frame_len (uint16)
        move.l  a0,sb_pos
        tst.w   d6
        beq.s   .rf_zero
        move.l  d6,d0
        bsr.w   ensure_bytes
        tst.l   d0
        beq.s   .rf_eof
        move.l  sb_pos(pc),a0
        lea     cur_frame_buf,a1
        move.l  d6,d0
        lsr.l   #1,d0
        subq.w  #1,d0
.rf_cp: move.w  (a0)+,(a1)+
        dbf     d0,.rf_cp
        move.l  a0,sb_pos
        move.l  d6,d0
        rts
.rf_zero:
        moveq   #0,d0
        rts
.rf_eof:
        moveq   #-1,d0
        rts

; ----------------------------------------------------------------------------
; play_stream_frame - odtwarza klatke z cur_frame_buf (raw V64P lub delta V64C)
; ----------------------------------------------------------------------------
play_stream_frame:
        movem.l d0-d5/a0-a2,-(sp)
        tst.b   is_v64c
        beq.s   .poly_loop
        ; Bezstratny dekoder delta V64C (cur_frame_buf -> dec_frame_buf)
        lea     cur_frame_buf,a0
        lea     dec_frame_buf,a1
        bsr.s   decode_v64c
        lea     dec_frame_buf,a0
.poly_loop:
        move.w  (a0)+,d0
        bpl.s   .do_poly
        cmp.w   #-2,d0
        bne.s   .frame_done
        ; op = -2: dynamiczna 4-kolorowa paleta AGA (c0..c3 RGB12)
        move.w  (a0)+,cop_c0
        move.w  (a0)+,cop_c1
        move.w  (a0)+,cop_c2
        move.w  (a0)+,cop_c3
        bra.s   .poly_loop
.do_poly:
        move.l  a0,a1
        bsr.w   draw_polygon_mode
        moveq   #0,d1
        move.w  (a0)+,d1
        lsl.l   #2,d1
        add.l   d1,a0
        bra.s   .poly_loop
.frame_done:
        movem.l (sp)+,d0-d5/a0-a2
        rts

; a0 = zrodlo V64C (bajtowe delty), a1 = cel V64P (int16)
decode_v64c:
        movem.l d0-d4/a0-a1,-(sp)
.dc_poly:
        move.b  (a0)+,d0                ; op (bajtowy odczyt -> zawsze bezpieczny!)
        lsl.w   #8,d0
        move.b  (a0)+,d0
        move.w  d0,(a1)+
        bpl.s   .dc_cnt
        cmp.w   #-2,d0
        bne.s   .dc_done
        ; op = -2: skopiuj 8 bajtow palety (4 slowa RGB12)
        moveq   #7,d2
.dc_p:  move.b  (a0)+,(a1)+
        dbf     d2,.dc_p
        bra.s   .dc_poly
.dc_cnt:
        move.b  (a0)+,d1                ; cnt
        lsl.w   #8,d1
        move.b  (a0)+,d1
        move.w  d1,(a1)+
        beq.s   .dc_poly
        ; Pierwszy wierzcholek: pelne x.i16, y.i16
        move.b  (a0)+,d2                ; px
        lsl.w   #8,d2
        move.b  (a0)+,d2
        move.b  (a0)+,d3                ; py
        lsl.w   #8,d3
        move.b  (a0)+,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        subq.w  #2,d1
        bmi.s   .dc_poly
.dc_v:  move.b  (a0)+,d0                ; dx (-128 = escape -> pelne x,y!)
        cmp.b   #$80,d0
        beq.s   .dc_abs
        ext.w   d0
        add.w   d0,d2
        move.b  (a0)+,d0                ; dy
        ext.w   d0
        add.w   d0,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.dc_v
        bra.s   .dc_poly
.dc_abs:
        move.b  (a0)+,d2                ; nieparzysty odczyt big-endian x.i16
        lsl.w   #8,d2
        move.b  (a0)+,d2
        move.b  (a0)+,d3                ; nieparzysty odczyt big-endian y.i16
        lsl.w   #8,d3
        move.b  (a0)+,d3
        move.w  d2,(a1)+
        move.w  d3,(a1)+
        dbf     d1,.dc_v
        bra.s   .dc_poly
.dc_done:
        movem.l (sp)+,d0-d4/a0-a1
        rts

; ----------------------------------------------------------------------------
; Paula DMA Streaming Audio (28150 Hz, 2 x 16384 B w Chip RAM)
; ----------------------------------------------------------------------------
setup_paula_stream:
        bset    #1,$bfe201
        bclr    #1,$bfe001
        lea     CUSTOM,a5
        clr.l   pcm_played
        clr.w   pcm_buf_idx

        lea     dma_buf_a,a1
        bsr.w   read_pcm_chunk
        lea     dma_buf_b,a1
        bsr.w   read_pcm_chunk

        move.w  #$0780,INTENA(a5)
        move.w  #$0780,INTREQ(a5)
        move.w  #$000f,DMACON(a5)

        lea     dma_buf_a,a0
        move.l  a0,AUD0LCH(a5)
        move.l  a0,AUD1LCH(a5)
        move.w  #AUDIO_BUF_SIZE/2,AUD0LEN(a5)
        move.w  #AUDIO_BUF_SIZE/2,AUD1LEN(a5)
        move.w  #AUDIO_PER,AUD0PER(a5)
        move.w  #AUDIO_PER,AUD1PER(a5)
        move.w  #60,AUD0VOL(a5)
        move.w  #60,AUD1VOL(a5)

        move.w  #$8203,DMACON(a5)
        moveq   #3,d1
.w_ln:  move.b  $dff006,d0
.w_l2:  cmp.b   $dff006,d0
        beq.s   .w_l2
        dbf     d1,.w_ln
        move.w  #$0180,INTREQ(a5)
        lea     dma_buf_b,a0
        move.l  a0,AUD0LCH(a5)
        move.l  a0,AUD1LCH(a5)
        rts

poll_paula_dma:
        movem.l d0-d1/a0-a2/a5,-(sp)
        lea     CUSTOM,a5
        move.w  INTREQR(a5),d0
        btst    #7,d0
        beq.s   .no_swap
        move.w  #$0080,INTREQ(a5)
        add.l   #AUDIO_BUF_SIZE,pcm_played
        eor.w   #1,pcm_buf_idx
        beq.s   .arm_b
        lea     dma_buf_a,a1
        move.l  a1,AUD0LCH(a5)
        move.l  a1,AUD1LCH(a5)
        bsr.s   read_pcm_chunk
        bra.s   .no_swap
.arm_b: lea     dma_buf_b,a1
        move.l  a1,AUD0LCH(a5)
        move.l  a1,AUD1LCH(a5)
        bsr.s   read_pcm_chunk
.no_swap:
        movem.l (sp)+,d0-d1/a0-a2/a5
        rts

read_pcm_chunk:
        movem.l d0-d3/a0-a1/a6,-(sp)
        move.l  a1,a2
        move.l  fh_pcm(pc),d1
        beq.s   .rp_zero
        move.l  a2,d2
        move.l  #AUDIO_BUF_SIZE,d3
        move.l  dos_base(pc),a6
        jsr     -42(a6)                 ; Read()
        tst.l   d0
        ble.s   .rp_zero
        cmp.l   #AUDIO_BUF_SIZE,d0
        bge.s   .rp_dn
        ; Uzupelnij reszte cisza (0)
        lea     (a2,d0.l),a0
        move.l  #AUDIO_BUF_SIZE,d1
        sub.l   d0,d1
.rp_p:  clr.b   (a0)+
        subq.l  #1,d1
        bgt.s   .rp_p
        bra.s   .rp_dn
.rp_zero:
        move.w  #(AUDIO_BUF_SIZE/4)-1,d0
.rp_z:  clr.l   (a2)+
        dbf     d0,.rp_z
.rp_dn: movem.l (sp)+,d0-d3/a0-a1/a6
        rts

        cnop    0,4
arg_ptr:          dc.l 0
arg_len:          dc.l 0
dos_base:         dc.l 0
fh_v64:           dc.l 0
fh_pcm:           dc.l 0
frame_count:      dc.l 0
audio_hz:         dc.l AUDIO_HZ
stream_frame_idx: dc.l 0
target_frame:     dc.l 0
exit_armed:       dc.b 0
is_v64c:          dc.b 0
is_v64l:          dc.b 0
is_v64q:          dc.b 0
        even
lz_blk_hdr:       dc.l 0,0
v64_pal:          dc.w 0,0,0,0
sb_pos:           dc.l 0
sb_end:           dc.l 0
pcm_played:       dc.l 0
pcm_buf_idx:      dc.w 0
disp_bpl1:        dc.l 0
disp_bpl2:        dc.l 0
draw_bpl1:        dc.l 0
draw_bpl2:        dc.l 0
bbox_x1:          dc.w 0
bbox_x2:          dc.w 0
bbox_y1:          dc.w 0
bbox_y2:          dc.w 0
has_bpl2:         dc.b 0
bpl2_dirty:       dc.b 0
cur_frame:        dc.w 0
vec_frame_table:  dc.l 0
dos_name:         dc.b "dos.library",0
        even
v64_hdr:          ds.l 4
path_v64:         ds.b 128
path_pcm:         ds.b 128

        include "gfx_astral_2bpl.i"
        section code,code
        include "vec_raster_640p.i"

        section audio_chip,bss_c
        cnop    0,8
dma_buf_a:     ds.b AUDIO_BUF_SIZE
dma_buf_b:     ds.b AUDIO_BUF_SIZE

        section vec_fast,bss_p
        cnop    0,4
fill_lut:      ds.l 131072
edge_buf:      ds.b BPL_SIZE
fast_bpl1:     ds.b BPL_SIZE
fast_bpl2:     ds.b BPL_SIZE
stream_buf:    ds.b STREAM_BUF_SZ
cur_frame_buf: ds.b 65536
dec_frame_buf: ds.b 65536
lz_comp_buf:   ds.b 65536
        end
