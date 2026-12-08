; ============================================================================
; AMIGA 1200 VECTOR ENGINE (AGA 3.0 — Unified 21st-Century 3D Pipeline)
; Standalone Showcase & Inter-Engine IPC ("VECT") Host
; ============================================================================
        machine 68040
        section code,code

start:
        movem.l d0-a6,-(sp)
        clr.b   req_hires_flag
        cmp.l   #IPC_MAGIC_ID,IPC_MAGIC(a0)
        bne.s   .standalone
        bsr.w   vec_ipc_validate
        btst    #2,IPC_FLAGS+1(a0)      ; bit 2 IPC_FLAGS = wymus 640x256 Hi-Res
        beq.s   .init_hw
        move.b  #1,req_hires_flag
        bra.s   .init_hw
.standalone:
        clr.l   vec_ipc_active_ptr
        ; Sprawdz argument CLI (a0 = cmdline, d0 = len): szukaj 'H' lub '6' (HIRES / 640)
        tst.l   d0
        ble.s   .init_hw
        subq.w  #1,d0
.arg_lp:move.b  (a0)+,d1
        cmp.b   #'H',d1
        beq.s   .set_hr
        cmp.b   #'h',d1
        beq.s   .set_hr
        cmp.b   #'6',d1
        beq.s   .set_hr
        dbf     d0,.arg_lp
        bra.s   .init_hw
.set_hr:move.b  #1,req_hires_flag

.init_hw:
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program

        ; Zaladuj 256-kolorowa palete AGA do rejestrów sprzetowych
        lea     aga_pal256,a0
        lea     aga_palette_24bit,a1
        move.w  #255,d0
.cp_p:  move.l  (a0)+,(a1)+
        dbf     d0,.cp_p
        bsr.w   load_aga_palette_256

        clr.w   demo_tick
        clr.w   scene_idx

main_loop:
        bsr.w   wait_vbl

        ; Tyknij zewnetrzna muzyke .MOD jesli wywolano przez IPC
        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .no_mod
        move.l  d0,a0
        btst    #1,IPC_FLAGS+1(a0)
        beq.s   .no_mod
        move.l  IPC_AUDIO_PTR(a0),d0
        beq.s   .no_mod
        move.l  d0,a2
        jsr     (a2)
.no_mod:
        bsr.w   vec_clear_nebula
        bsr.w   vec_draw_stars

        ; Wyczysc Z-buffer 320x256
        lea     zbuf_3d,a0
        move.w  #38399,d0
        move.l  #$7fff7fff,d1
.cl_zb: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl_zb

        move.w  demo_tick(pc),d2
        move.w  d2,d0
        lsr.w   #7,d0
        and.w   #3,d0

        cmp.w   #1,d0
        beq.w   .sc_lucifer
        cmp.w   #2,d0
        beq.w   .sc_falcon
        cmp.w   #3,d0
        beq.w   .sc_explosion

        ; SCENA 0: Wysokopoligonowa Stacja Orbitalna Coriolis (Gouraud + Phong)
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_coriolis_verts,a0
        move.w  #hp_coriolis_vcount,d7
        clr.w   d4
        clr.w   d5
        move.w  #740,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_coriolis_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_lucifer:
        ; SCENA 1: Pancernik SD Lucifer (Gouraud + Phong)
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        clr.w   d4
        move.w  #-15,d5
        move.w  #660,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_falcon:
        ; SCENA 2: Mysliwiec Aether Falcon Mk.II z beczka 3D (Gouraud + Phong)
        move.w  d2,d0
        muls.w  #6,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        clr.w   d4
        move.w  #-15,d5
        move.w  #480,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_explosion:
        ; SCENA 3: Destrukcja rdzenia + system 64 czasteczek 3D
        move.w  d2,d0
        muls.w  #5,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        clr.w   d4
        move.w  #-15,d5
        move.w  #1050,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh
        move.w  #320,d0
        move.w  #240,d1
        move.w  d2,d3
        and.w   #127,d3
        lsr.w   #1,d3
        add.w   #10,d3
        move.w  d3,d2
        bsr.w   vec_draw_particles

.present:
        bsr.w   c2p_640x480_to_aga
        move.b  #1,swap_ready

        addq.w  #1,demo_tick

        ; Sprawdz limit klatek IPC jesli uruchomiono z gry
        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .chk_exit
        move.l  d0,a0
        move.w  IPC_FRAME_CNT(a0),d1
        beq.s   .chk_exit
        cmp.w   demo_tick(pc),d1
        ble.s   .ipc_ok

.chk_exit:
        move.b  $bfec01,d0
        not.b   d0
        ror.b   #1,d0
        cmp.b   #$45,d0                 ; ESC
        beq.s   .user_skip
        btst    #6,CIAAPRA              ; LMB / Fire
        beq.s   .user_skip
        bra.w   main_loop

.ipc_ok:
        moveq   #IPC_ST_OK,d0
        moveq   #0,d1
        bra.s   .commit
.user_skip:
        moveq   #IPC_ST_SKIPPED,d0
        moveq   #0,d1
.commit:
        move.w  demo_tick(pc),d2
        bsr.w   vec_ipc_commit_out
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

        even
demo_tick:      dc.w 0
req_hires_flag: dc.b 0,0
scene_idx:  dc.w 0
rot_m00:    dc.w 256,0,0,0,256,0,0,0,256

disp_bpl1:  dc.l 0
disp_bpl2:  dc.l 0
disp_bpl3:  dc.l 0
disp_bpl4:  dc.l 0
disp_bpl5:  dc.l 0
disp_bpl6:  dc.l 0
disp_bpl7:  dc.l 0
disp_bpl8:  dc.l 0
draw_bpl1:  dc.l 0
draw_bpl2:  dc.l 0
draw_bpl3:  dc.l 0
draw_bpl4:  dc.l 0
draw_bpl5:  dc.l 0
draw_bpl6:  dc.l 0
draw_bpl7:  dc.l 0
draw_bpl8:  dc.l 0

; Adapter wywolan z vector_engine_unified.i (fs2_draw_mini_text -> stub w standalone)
fs2_draw_mini_text:
input_update_controls:
thea1200_read_peripherals:
pt_music:
fs2_audio_tick:
fs2_wait_release:
        rts

fs2_pr_timer:   dc.w 0
kbd_held_raw:   dc.b $ff,0
fs2_in_a1_0:    dc.b "VECTOR ENGINE AGA 3.0",0
fs2_in_a1_1:    dc.b "GOURAUD + PHONG + 3D PARTICLES",0
fs2_in_a1_2:    dc.b "HIGH-POLY SUBDIVIDED MESHES",0
fs2_in_a2_1:    dc.b "BATTLESHIP SD LUCIFER",0
fs2_in_a2_2:    dc.b "50 FPS FULL-SCREEN AGA PIPELINE",0
fs2_in_a3_1:    dc.b "INTERCEPTOR AETHER FALCON MK.II",0
fs2_in_a3_2:    dc.b "INTER-ENGINE IPC VECT READY",0
        even

        section vec_data,data_p
        even
aga_pal256:     incbin "../assets/pal256.bin"
        even
sin_tab_1024:
        incbin "../assets/sin1024.bin"
        even

        section code,code
        include "engine_ipc.i"
        include "gfx_engine.i"
        include "c2p_chunky.i"
        include "vector_engine_unified.i"

        section vec_fast,bss_p
        even
chunky_buf:     ds.b 307200
zbuf_3d:        ds.b 614400
