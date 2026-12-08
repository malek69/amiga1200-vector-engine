; ============================================================================
; AMIGA 1200 / THEA1200 UNIFIED 3D VECTOR ENGINE v2.0.0
; 640x256 PAL AGA Hi-Res (256 Colors) | Gouraud + Phong | 3D Star Tunnel
; ============================================================================
        machine 68040
        section code,code

start:
        movem.l d0-a6,-(sp)
        cmp.l   #IPC_MAGIC_ID,IPC_MAGIC(a0)
        bne.s   .standalone
        bsr.w   vec_ipc_validate
        bra.s   .init_hw
.standalone:
        clr.l   vec_ipc_active_ptr

.init_hw:
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program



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
        move.w  d1,vec_light_z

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
        lea     chunky_buf,a0
        move.w  #19199,d0
        moveq   #0,d1
.nb_cl: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.nb_cl
        bsr.w   vec_draw_stars

        ; Wyczysc Z-buffer 640x256 (327680 B)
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
        beq.w   .sc_battle

        ; SCENA 0: Stacja Orbitalna Coriolis (stal + zloto + karmazyn, pelny obrot 3D XYZ)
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
        move.w  #620,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_coriolis_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_lucifer:
        ; SCENA 1: Pancernik SD Lucifer (karmazyn + zloto + orbitujace swiatlo)
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        muls.w  #2,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        clr.w   d4
        move.w  #-10,d5
        move.w  #560,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_falcon:
        ; SCENA 2: Mysliwiec Aether Falcon Mk.II (stal + zlota kabina + turkusowe skrzydla)
        move.w  d2,d0
        muls.w  #5,d0
        move.w  d2,d1
        muls.w  #3,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        clr.w   d4
        move.w  #-10,d5
        move.w  #440,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh
        bra.w   .present

.sc_battle:
        ; SCENA 3: Wieloobiektowa bitwa 3D (SD Lucifer + mysliwiec Aether Falcon + 3D czasteczki i odlamki!)
        move.w  d2,d0
        muls.w  #4,d0
        move.w  d2,d1
        move.w  #40,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_lucifer_verts,a0
        move.w  #hp_lucifer_vcount,d7
        move.w  #-130,d4
        move.w  #-10,d5
        move.w  #760,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_lucifer_tris,a0
        move.b  #96,d5
        bsr.w   vec_draw_gouraud_mesh

        move.w  demo_tick(pc),d2
        move.w  d2,d0
        muls.w  #6,d0
        move.w  d2,d1
        muls.w  #3,d1
        move.w  d2,d2
        bsr.w   vec_set_rot_xyz
        lea     hp_falcon_verts,a0
        move.w  #hp_falcon_vcount,d7
        move.w  #165,d4
        move.w  #15,d5
        move.w  #560,d6
        bsr.w   vec_transform_hp_mesh
        lea     hp_falcon_tris,a0
        move.b  #32,d5
        bsr.w   vec_draw_gouraud_mesh

        move.w  demo_tick(pc),d2
        move.w  d2,d0
        and.w   #15,d0
        asr.w   #1,d0
        move.w  d0,vec_light_boost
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
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

        even
demo_tick:  dc.w 0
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
pt_music:
fs2_audio_tick:
fs2_wait_release:
        rts

fs2_pr_timer:   dc.w 0
kbd_held_raw:   dc.b $ff,0
fs2_in_a1_0:    dc.b "VECTOR ENGINE 3D",0
fs2_in_a1_1:    dc.b "GOURAUD + PHONG",0
fs2_in_a1_2:    dc.b "640x256 AGA HIRES",0
fs2_in_a2_1:    dc.b "SD LUCIFER",0
fs2_in_a2_2:    dc.b "MULTI-MATERIAL 3D",0
fs2_in_a3_1:    dc.b "AETHER FALCON MK.II",0
fs2_in_a3_2:    dc.b "3D BATTLE SHOWCASE",0
        even

        section vec_data,data_p
        even
        even
aga_palette_64:
        ; 0..7: Glebia kosmosu + jasne gwiazdy 3D
        dc.l    $00020a,$010412,$02061a,$030824,$040b2e,$060e38,$88aadd,$ffffff
        ; 8..35 (28 odcieni): Stalowo-chromowy blekit z bialym blyskiem Phonga
        dc.l    $08101c,$0c1626,$101e32,$15263e,$1a2e4a,$203757,$264064,$2d4a72
        dc.l    $345480,$3c5f8e,$446a9c,$4d76aa,$5682b8,$608ec6,$6a9bd4,$75a8e0
        dc.l    $80b4ea,$8cc0f2,$98ccf8,$a5d7fc,$b2e1ff,$c0eaff,$cef2ff,$dcf8ff
        dc.l    $e8fcff,$f2feff,$faffff,$ffffff
        ; 36..63 (28 odcieni): Zloto / Miedz / Karmazynowo-ognisty zar
        dc.l    $1a0602,$280a04,$381006,$481608,$581e0a,$6a270d,$7c3110,$8e3c14
        dc.l    $a04818,$b2551c,$c26320,$d07226,$dc812d,$e69135,$ee9f3f,$f4ad4b
        dc.l    $f8ba58,$fcc667,$fed178,$ffdc8b,$ffe59f,$ffedb4,$fff4ca,$fff9de
        dc.l    $fffcef,$fffef7,$ffffff,$ffffff

        even
sin_tab_1024:   incbin "../assets/sin1024.bin"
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
