; ============================================================================
; main_640p.s - Czysty odtwarzacz wektorowy AGA 640x480 Non-Interlaced 50 Hz
; ============================================================================
; Prawdziwy tryb progressive (BPLCON0=$2241, SHRES, BEAMCON0=$5BB0, HTOTAL=$71,
; VTOTAL=$26D = 622 linie -> 50.02 Hz, ~31.11 kHz, zero przeplotu).
; Zweryfikowany w Amiberry v8.6.1 (4 narozniki widoczne, 0 ucietych pikseli).

        machine 68020
        section code,code

CUSTOM      equ $dff000
INTREQR     equ $01e
INTREQ      equ $09c
INTENA      equ $09a
DMACON      equ $096
CIAAPRA     equ $bfe001
BPL_W       equ 640
BPL_H       equ 480
BPL_ROW     equ 80
BPL_SIZE    equ BPL_ROW*BPL_H           ; 38400 B (800 * 48 B, bez reszty!)

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program

        bsr.w   init_fill_lut
        bsr.w   setup_paula
        move.l  #0,vbl_tick
        move.l  #0,pcm_played
        move.w  #$ffff,last_frame
        clr.b   has_bpl2

mainloop:
        bsr.w   poll_paula_dma

        ; Wylicz numer klatki prosto z zegara DMA audio (zero dryfu A/V!)
        move.l  pcm_played(pc),d0
        mulu.l  #50,d0
        divu.l  #AUDIO_HZ,d0
        move.w  vec_frame_count(pc),d1
        cmp.w   d1,d0
        blo.s   .f_ok
        ; Zapetl demo od poczatku
        clr.l   pcm_played
        move.l  #pcm_start,pcm_pos
        clr.l   vbl_tick
        moveq   #0,d0
.f_ok:
        cmp.w   last_frame(pc),d0
        beq.s   .skip_draw
        move.w  d0,cur_frame
        move.w  d0,last_frame

        bsr.w   clear_fast_buffers
        bsr.w   play_vector_frame
        bsr.w   copy_fast_to_chip
        move.b  #1,swap_ready

.skip_draw:
        bsr.w   wait_vbl

        ; Wyjscie: LMB, Fire joysticka lub ESC ($45 -> $bfec01 = $75)
        btst    #6,CIAAPRA
        beq.s   shutdown
        btst    #7,CIAAPRA
        beq.s   shutdown
        cmp.b   #$75,$bfec01
        bne.w   mainloop

shutdown:
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

        cnop    0,4
pcm_pos:     dc.l 0
pcm_played:  dc.l 0
pcm_buf_idx: dc.w 0
disp_bpl1:   dc.l 0
disp_bpl2:   dc.l 0
draw_bpl1:   dc.l 0
draw_bpl2:   dc.l 0
cur_frame:   dc.w 0
last_frame:  dc.w $ffff
bbox_x1:     dc.w 0
bbox_x2:     dc.w 0
bbox_y1:     dc.w 0
bbox_y2:     dc.w 0
has_bpl2:    dc.b 0
bpl2_dirty:  dc.b 0
        even

        include "gfx_640p.i"
        section code,code
        include "vec_raster_640p.i"
        include "audio_640p.i"
        section code,code
        include "scene_data.i"

        section audio_fast,data_p
        cnop    0,4
pcm_start:
        incbin  "demo_audio.raw"
pcm_end:

        section audio_chip,bss_c
        cnop    0,8
dma_buf_a: ds.b 8192
dma_buf_b: ds.b 8192

        section vec_fast,bss_p
        cnop    0,4
fill_lut:  ds.l 131072
edge_buf:  ds.b BPL_SIZE
fast_bpl1: ds.b BPL_SIZE
fast_bpl2: ds.b BPL_SIZE
