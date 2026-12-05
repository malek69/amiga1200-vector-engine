; ============================================================================
; src/depth_sort.i - Transformacja do Camera Space + Painter's Algorithm Sort
; ============================================================================
        section code,code

; Transformuje wierzcholki modelu [x,y,z] do przestrzeni kamery [cx,cy,cz]
; Wejscie: a0 -> model verts, a1 -> cam_verts, d7.w = count, d4..d6 = pos_x..z
transform_cam_verts:
        movem.l d0-d7/a0-a3,-(sp)
        subq.w  #1,d7
        blt.s   .tc_done
        lea     rot_mat,a2
.tc_lp: move.w  (a0)+,d0
        move.w  (a0)+,d1
        move.w  (a0)+,d2

        move.w  (a2),d3
        muls.w  d0,d3
        move.l  d3,a3
        move.w  2(a2),d3
        muls.w  d1,d3
        add.l   d3,a3
        move.w  4(a2),d3
        muls.w  d2,d3
        add.l   d3,a3
        move.l  a3,d3
        asr.l   #8,d3
        asr.l   #6,d3
        add.w   d4,d3
        move.w  d3,(a1)+                ; cx

        move.w  6(a2),d3
        muls.w  d0,d3
        move.l  d3,a3
        move.w  8(a2),d3
        muls.w  d1,d3
        add.l   d3,a3
        move.w  10(a2),d3
        muls.w  d2,d3
        add.l   d3,a3
        move.l  a3,d3
        asr.l   #8,d3
        asr.l   #6,d3
        add.w   d5,d3
        move.w  d3,(a1)+                ; cy

        move.w  12(a2),d3
        muls.w  d0,d3
        move.l  d3,a3
        move.w  14(a2),d3
        muls.w  d1,d3
        add.l   d3,a3
        move.w  16(a2),d3
        muls.w  d2,d3
        add.l   d3,a3
        move.l  a3,d3
        asr.l   #8,d3
        asr.l   #6,d3
        add.w   d6,d3
        move.w  d3,(a1)+                ; cz
        dbf     d7,.tc_lp
.tc_done:
        movem.l (sp)+,d0-d7/a0-a3
        rts

; Sortuje liste scianek [avg_z.w, offset.w] malejaco (od najdalszej do najblizszej)
; Wejscie: a0 -> sort_list, d7.w = liczba scianek
sort_faces_painters:
        movem.l d0-d4/a0-a2,-(sp)
        cmp.w   #2,d7
        blt.s   .sf_done
        moveq   #1,d1                   ; i = 1
.sf_out:
        cmp.w   d7,d1
        bge.s   .sf_done
        move.l  (a0,d1.w*4),d2          ; key = [z.w | offset.w]
        move.w  d1,d0
        subq.w  #1,d0                   ; j = i - 1
.sf_in: tst.w   d0
        blt.s   .sf_ins
        move.l  (a0,d0.w*4),d3
        cmp.l   d2,d3                   ; sortuj malejaco po gornych 16 bitach (Z)
        bge.s   .sf_ins
        move.l  d3,4(a0,d0.w*4)
        subq.w  #1,d0
        bra.s   .sf_in
.sf_ins:
        move.l  d2,4(a0,d0.w*4)
        addq.w  #1,d1
        bra.s   .sf_out
.sf_done:
        movem.l (sp)+,d0-d4/a0-a2
        rts

        section vec_fast,bss_p
        even
cam_verts:  ds.w 256*3
sort_list:  ds.l 256
