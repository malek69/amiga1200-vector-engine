; ============================================================================
; AMIGA 1200 / THEA1200 UNIFIED 3D VECTOR ENGINE v2.0.3
; 640x480 PAL AGA Hi-Res (256 Colors) | Gouraud + Phong | 3D Star Tunnel
; ============================================================================
        machine 68040
        section code,code

start:

        movem.l d0-a6,-(sp)
        tst.l   d0
        bne.s   .standalone
        move.l  a0,d1
        beq.s   .standalone
        bsr.w   vec_ipc_validate
        tst.l   d0
        bmi.w   exit_program
        bra.s   .init_hw
.standalone:
        clr.l   vec_ipc_active_ptr

.init_hw:
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program
        lea     rgb32_256_table+4,a0
        bsr.w   load_aga_256_palette
        bsr.w   pt_init
        move.w  #$820f,$dff096



        clr.w   demo_tick

main_loop:

        ; Orbitujace zrodlo swiatla 3D (refleksy Phonga przesuwaja sie po pancerzu!)
        move.w  demo_tick(pc),d0
        muls.w  #6,d0
        and.w   #$3ff,d0
        lea     sin_tab_1024,a0
        move.w  (a0,d0.w*2),d1
        asr.w   #1,d1
        move.w  d1,vec_light_x
        add.w   #256,d0
        and.w   #$3ff,d0
        move.w  (a0,d0.w*2),d1
        asr.w   #1,d1
        neg.w   d1
        move.w  d1,vec_light_y
        move.w  #-200,vec_light_z

        ; Audio .MOD (zewnetrzny IPC lub wbudowany)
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
        tst.l   vec_ipc_active_ptr(pc)
        bne.s   .skip_lmod
        bsr.w   pt_music
.skip_lmod:
        lea     chunky_buf,a0
        move.w  #19199,d0
        moveq   #0,d1
.nb_cl: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.nb_cl
        bsr.w   vec_draw_stars

        ; Wyczysc Z-buffer 640x480 (327680 B)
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
        beq.w   .act2_squadron
        cmp.w   #2,d0
        beq.w   .act3_lucifer
        cmp.w   #3,d0
        beq.w   .act4_explosion

        ; AKT 1: Lot przez wielokolorowy Tunel Cyber-Przestrzeni 3D + mysliwiec eskorty!
        clr.w   d0
        clr.w   d1
        muls.w  #4,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_tunnel_verts,a0
        move.w  #hp_tunnel_vcount,d7
        clr.w   d4
        clr.w   d5
        move.w  demo_tick(pc),d6
        muls.w  #12,d6
        ext.l   d6
        divs.w  #400,d6
        swap    d6
        neg.w   d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_tunnel_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh

        move.w  demo_tick(pc),d0
        nop
        and.w   #$3ff,d0
        lea     sin_tab_1024,a1
        move.w  (a1,d0.w*2),d2
        asr.w   #1,d2
        move.w  #28,d0
        clr.w   d1
        bsr.w   vec_set_rot_xyz
        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        clr.w   d4
        move.w  #15,d5
        move.w  #470,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #64,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.act2_squadron:
        ; AKT 2: Przelot eskadry 3 mysliwcow w formacji 3D (Z: 980 -> 420)
        move.w  d2,d3
        and.w   #127,d3
        move.w  #980,d7
        move.w  d3,d0
        muls.w  #4,d0
        sub.w   d0,d7

        move.w  d2,d0
        muls.w  #3,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  #35,d2
        bsr.w   vec_set_rot_xyz

        lea     hp_falcon_verts,a0
        move.w  d7,-(sp)
        move.w  #hp_falcon_vcount,d7
        clr.w   d4
        move.w  #-25,d5
        move.w  (sp),d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh

        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        move.w  #-340,d4
        move.w  #30,d5
        move.w  (sp),d6
        add.w   #140,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh

        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        move.w  #340,d4
        move.w  #30,d5
        move.w  (sp)+,d6
        add.w   #140,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.act3_lucifer:
        ; AKT 3: Bliski przelot nad pancernikiem SD Lucifer (odbicia Phonga)
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  #30,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        clr.w   d4
        move.w  #-10,d5
        move.w  #540,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.act4_explosion:
        ; AKT 4: Eksplozja rdzenia + 64 czasteczki 3D + 16 odlamkow w Z-Buforze
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        move.w  #45,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        clr.w   d4
        move.w  #-10,d5
        move.w  #620,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh

        move.w  demo_tick(pc),d2
        move.w  d2,d0
        and.w   #15,d0
        asr.w   #1,d0
        move.w  d0,vec_light_boost
        move.w  #320,d0
        move.w  #240,d1
        and.w   #127,d2
        lsr.w   #1,d2
        add.w   #14,d2
        bsr.w   vec_draw_particles
        move.b  #96,d5
        bsr.w   vec_draw_3d_debris
        clr.w   vec_light_boost

.present:
        bsr.w   c2p_640x480_to_aga
        move.b  #1,swap_ready
        bsr.w   wait_vbl

        addq.w  #1,demo_tick

        move.l  vec_ipc_active_ptr(pc),d0
        beq.s   .chk_exit
        move.l  d0,a0
        move.w  IPC_FRAME_CNT(a0),d1
        beq.s   .chk_exit
        cmp.w   demo_tick(pc),d1
        ble.s   .ipc_ok

.chk_exit:
        cmp.w   #50,demo_tick(pc)
        blo.w   main_loop
        move.b  $bfec01,d0
        not.b   d0
        ror.b   #1,d0
        cmp.b   #$45,d0
        beq.s   .user_skip
        btst    #6,CIAAPRA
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
        move.w  #$000f,$dff096
        move.w  #$000f,$dff096
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

        even
demo_tick:  dc.w 0
last_vpos_line: dc.w 0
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

fs2_draw_mini_text:
input_update_controls:
thea1200_read_peripherals:
fs2_audio_tick:
fs2_wait_release:
        rts

fs2_pr_timer:   dc.w 0
kbd_held_raw:   dc.b $ff,0
fs2_in_a1_0:    dc.b "VECTOR ENGINE 3D",0
fs2_in_a1_1:    dc.b "GOURAUD + PHONG",0
fs2_in_a1_2:    dc.b "640x480 AGA HIRES",0
fs2_in_a2_1:    dc.b "SD LUCIFER",0
fs2_in_a2_2:    dc.b "MULTI-MATERIAL 3D",0
fs2_in_a3_1:    dc.b "AETHER FALCON MK.II",0
fs2_in_a3_2:    dc.b "3D BATTLE SHOWCASE",0
        even

        section vec_data,data_p
        even
        even
        include "../data/rgb32_256.i"
        even
sin_tab_1024:   incbin "../assets/sin1024.bin"
        even
        section mod_chip,data_c
mod_data:       incbin "../assets/demo_track.mod"
        even
pt_silence_word: dc.l 0
        even

        section code,code
        include "engine_ipc.i"
        include "pt_mod_sfx.i"
        include "gfx_engine.i"
        include "c2p_chunky.i"
        include "vector_engine_unified.i"

        section vec_fast,bss_p
        even
chunky_buf:     ds.b 307200
zbuf_3d:        ds.b 614400
morph_verts_buf: ds.b 4096

vec_cockpit_mode: dc.b 0
    even
