; src/main.s - AGA 3D Cutscene & Briefing Engine (Aura 3D IPC + Disk Loader)
        machine 68020
        section code,code

start:
        movem.l d0-a6,-(sp)
        cmp.l   #IPC_MAGIC_ID,IPC_MAGIC(a0)
        bne.s   .standalone
        bsr.w   vec_ipc_validate
        bra.s   .try_disk
.standalone:
        clr.l   vec_ipc_active_ptr

.try_disk:
        ; Opcjonalny wczyt zewnetrznego modelu/sceny z dysku (gdy DOS aktywny)
        clr.b   has_disk_mesh
        lea     disk_mesh_name(pc),a0
        lea     disk_mesh_buf,a1
        move.l  #16384,d2
        bsr.w   load_file_from_disk
        tst.l   d0
        beq.s   .init_hw
        move.b  #1,has_disk_mesh

.init_hw:
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program

        ; Inicjalizuj SFX Pauli tylko gdy Aura 3D nie wymaga zachowania audio
        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .do_sfx_init
        move.l  d0,a0
        btst    #1,IPC_FLAGS+1(a0)      ; IPC_F_KEEP_AUDIO = 2
        bne.s   .skip_sfx_init
.do_sfx_init:
        bsr.w   init_paula_sfx
.skip_sfx_init:
        bsr.w   init_math3d
        bsr.w   init_starfield
        clr.l   vbl_tick
        clr.w   last_char_cnt
        clr.w   chosen_opt

        bsr.w   fast_clear_4planes

mainloop:
        bsr.w   dirty_reset_frame
        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .no_ext_mod
        move.l  d0,a0
        btst    #1,IPC_FLAGS+1(a0)
        beq.s   .no_ext_mod
        move.l  IPC_AUDIO_PTR(a0),d0
        beq.s   .no_ext_mod
        move.l  d0,a2
        jsr     (a2)                    ; Tyknij pt_music z gry nadrzednej (50 Hz)!
.no_ext_mod:
        bsr.w   update_blip_sfx

        ; 1. Pole gwiazd 3D w tle
        bsr.w   draw_planar_stars_3d

        ; 2. Obiekt w tle: Rdzen Ether Core (Z = 340)
        move.w  core_rx(pc),d0
        move.w  core_ry(pc),d1
        moveq   #0,d2
        bsr.w   build_rot_matrix

        lea     ether_core_mesh(pc),a0
        move.w  #-85,d4
        move.w  #18,d5
        move.w  #430,d6
        bsr.w   render_mesh_3d

        ; 3. Obiekt na pierwszym planie: z dysku / IPC_SCENE_PTR / domyslny Vespera
        move.w  rot_x(pc),d0
        move.w  rot_y(pc),d1
        move.w  rot_z(pc),d2
        bsr.w   build_rot_matrix

        lea     vespera_mesh(pc),a0
        tst.b   has_disk_mesh
        beq.s   .chk_ipc_mesh
        lea     disk_mesh_buf,a0
        bra.s   .draw_fg
.chk_ipc_mesh:
        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .draw_fg
        move.l  d0,a1
        move.l  IPC_SCENE_PTR(a1),d0
        beq.s   .draw_fg
        move.l  d0,a0
.draw_fg:
        move.w  #38,d4
        move.w  #-16,d5
        move.w  #215,d6
        bsr.w   render_mesh_3d

        ; 4. Taktyczny HUD odprawy + Typewriter z dzwiekiem Pauli
        lea     hud_top_str(pc),a0
        moveq   #3,d0
        moveq   #8,d1
        moveq   #15,d6
        bsr.w   draw_hud_string

        lea     hud_bot_str1(pc),a0
        move.l  vec_ipc_active_ptr(pc),d2
        beq.s   .def_txt
        move.l  d2,a1
        move.l  IPC_TEXTS_PTR(a1),d2
        beq.s   .def_txt
        move.l  d2,a0
.def_txt:
        move.l  vbl_tick(pc),d7
        lsr.l   #2,d7
        cmp.w   #40,d7
        bgt.s   .no_blip
        cmp.w   last_char_cnt(pc),d7
        beq.s   .no_blip
        move.w  d7,last_char_cnt
        bsr.w   trigger_blip_sfx
.no_blip:
        moveq   #2,d0
        move.w  #218,d1
        moveq   #14,d6
        bsr.w   draw_hud_string

        lea     hud_bot_str2(pc),a0
        moveq   #2,d0
        move.w  #238,d1
        moveq   #10,d6
        bsr.w   draw_hud_string

        ; 5. Transfer Fast RAM -> Chip RAM + VBL + wyczyszczenie bufora Fast RAM
        bsr.w   copy_fast_to_chip
        bsr.w   wait_vbl
        bsr.w   fast_clear_4planes

        addq.w  #1,core_rx
        subq.w  #1,core_ry
        addq.w  #2,rot_x
        addq.w  #2,rot_y
        addq.w  #1,rot_z

        ; Obsluga wyboru opcji [1] / [2] oraz wyjscia LMB / ESC
        move.b  $bfec01,d0
        not.b   d0
        ror.b   #1,d0                   ; zdekodowany kod rawkey
        cmp.b   #$01,d0                 ; klawisz '1'
        beq.s   .opt_1
        cmp.b   #$02,d0                 ; klawisz '2'
        beq.s   .opt_2
        cmp.b   #$45,d0                 ; klawisz ESC
        beq.s   .user_skip
        btst    #6,CIAAPRA              ; LMB / Fire
        beq.s   .user_skip
        bra.w   mainloop

.opt_1: moveq   #IPC_ST_CHOICE,d0
        moveq   #1,d1
        bra.s   .commit_exit
.opt_2: moveq   #IPC_ST_CHOICE,d0
        moveq   #2,d1
        bra.s   .commit_exit
.user_skip:
        moveq   #IPC_ST_SKIPPED,d0
        moveq   #0,d1
.commit_exit:
        move.w  vbl_tick+2(pc),d2
        bsr.w   vec_ipc_commit_out
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

        even
core_rx:        dc.w 15
core_ry:        dc.w 0
rot_x:          dc.w 35
rot_y:          dc.w 40
rot_z:          dc.w 18
last_char_cnt:  dc.w 0
chosen_opt:     dc.w 0
has_disk_mesh:  dc.b 0,0
disk_mesh_name: dc.b "cutscenes_vec3d/scene_mesh.vec",0
disk_mesh_fb:   dc.b "scene_mesh.vec",0
hud_top_str:    dc.b "TCS AETHER // HOLOGRAM TAKTYCZNY",0
hud_bot_str1:   dc.b "MISJA 1: OSLONA AETHER I ATAK",0
hud_bot_str2:   dc.b "[1] SZTURM: DZIALA  [2] ZWIAD: TARCZE",0
hud_bot_str3:   dc.b "[LMB / OGIEN] START DO KOKPITU",0
        even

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

        include "vespera_mesh.i"
        include "ether_core_mesh.i"
        include "engine_ipc.i"
        include "disk_loader.i"
        include "paula_sfx.i"
        include "gfx_engine.i"
        include "math3d.i"
        include "starfield3d.i"
        include "planar_stars.i"
        include "hud_text.i"
        include "depth_sort.i"
        include "clipper3d.i"
        include "lighting3d.i"
        include "dirty_c2p.i"
        include "mesh_renderer.i"
        include "fast_planar.i"

        section vec_fast,bss_p
        even
disk_mesh_buf:  ds.b 16384
poly_scratch:   ds.w 36
zbuf_3d:        ds.b 4
chunky_buf:     ds.b 4
