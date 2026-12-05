; ============================================================================
; src/mesh_renderer.i - Kompletny potok renderowania bryly 3D (Sort+Clip+Shade)
; Format modelu:
;   dc.w vert_count
;   [x.w, y.w, z.w] * vert_count
;   dc.w face_count
;   [v_cnt.w, base_col.b, edge_col.b, nx.b, ny.b, nz.b, pad.b, i0.w, i1.w, ...]
; ============================================================================
        section code,code

; Wejscie: a0 -> model_data, d4.w=pos_x, d5.w=pos_y, d6.w=pos_z
render_mesh_3d:
        movem.l d0-d7/a0-a5,-(sp)
        move.w  (a0)+,d7                ; vert_count
        lea     cam_verts,a1
        bsr.w   transform_cam_verts

        move.w  d7,d0
        mulu.w  #6,d0
        add.l   d0,a0                   ; a0 -> face_count
        move.l  a0,mesh_faces_ptr

        bsr.w   calc_local_light

        ; Zbuduj sort_list [avg_z.w, byte_offset.w] dla wszystkich scianek
        move.w  (a0)+,d7                ; face_count
        move.w  d7,mesh_face_cnt
        lea     sort_list,a1
        lea     cam_verts,a2
        moveq   #2,d5                   ; offset wzgledem mesh_faces_ptr
        subq.w  #1,d7
        blt.w   .rm_done

.sl_lp: move.w  (a0),d0                 ; v_cnt
        move.w  d0,d1
        subq.w  #1,d1
        lea     8(a0),a3                ; wskaznik na indeksy wierzcholkow
        moveq   #0,d2                   ; suma Z
.sz_lp: move.w  (a3)+,d3
        mulu.w  #6,d3
        add.w   4(a2,d3.w),d2           ; + cz
        dbf     d1,.sz_lp
        ext.l   d2
        divs.w  d0,d2                   ; avg_z
        swap    d2
        move.w  d5,d2                   ; dolne slowo = offset scianki
        move.l  d2,(a1)+

        ; Przejdz do nastepnej scianki: 8 + v_cnt*2 bajtow
        move.w  d0,d1
        add.w   d1,d1
        addq.w  #8,d1
        add.w   d1,d5
        add.w   d1,a0
        dbf     d7,.sl_lp

        ; Posortuj scianki od najdalszej do najblizszej
        lea     sort_list,a0
        move.w  mesh_face_cnt(pc),d7
        bsr.w   sort_faces_painters

        ; Renderuj posortowane scianki
        lea     sort_list,a5
        move.l  mesh_faces_ptr(pc),a4
        lea     cam_verts,a2
        move.w  mesh_face_cnt(pc),d7
        subq.w  #1,d7

.rf_lp: move.l  (a5)+,d0                ; dolne slowo = offset scianki
        lea     (a4,d0.w),a3            ; a3 -> naglowek scianki
        move.w  (a3)+,d4                ; v_cnt
        move.b  (a3)+,rm_base_col
        move.b  (a3)+,rm_edge_col
        move.b  (a3)+,rm_nx
        move.b  (a3)+,rm_ny
        move.b  (a3)+,rm_nz
        addq.l  #1,a3                   ; pad

        ; Zbuduj wielokat 3D w clip_in_poly [v_cnt, x, y, z, ...]
        lea     clip_in_poly,a0
        move.w  d4,(a0)+
        subq.w  #1,d4
.cp_v:  move.w  (a3)+,d1
        mulu.w  #6,d1
        move.w  (a2,d1.w),(a0)+         ; cx
        move.w  2(a2,d1.w),(a0)+        ; cy
        move.w  4(a2,d1.w),(a0)+        ; cz
        dbf     d4,.cp_v

        ; Obcinanie 3D Near-Plane + projekcja 2D -> poly_scratch
        lea     clip_in_poly,a0
        lea     poly_scratch,a1
        bsr.w   clip_and_project_poly
        tst.l   d0
        beq.w   .rf_next

        ; Backface Culling 2D
        lea     poly_scratch+2,a0
        move.w  4(a0),d0
        sub.w   (a0),d0
        move.w  10(a0),d1
        sub.w   2(a0),d1
        muls.w  d1,d0
        move.w  6(a0),d2
        sub.w   2(a0),d2
        move.w  8(a0),d3
        sub.w   (a0),d3
        muls.w  d3,d2
        sub.l   d2,d0
        ble.w   .rf_next

        ; Aktualizuj Dirty Bounding Box
        bsr.w   dirty_update_poly

        ; Dynamiczny Dot-Product Flat Shading
        move.b  rm_nx(pc),d0
        move.b  rm_ny(pc),d1
        move.b  rm_nz(pc),d2
        move.b  rm_base_col(pc),d6
        bsr.w   shade_face_dot

        ; Wypelnij wielokat
        lea     poly_scratch,a0
        and.b   #$0f,d6
        bsr.w   fast_fill_ngon

        ; Ostre krawedzie wektorowe
        lea     poly_scratch,a1
        move.w  (a1)+,d5
        move.w  (a1),rm_fx
        move.w  2(a1),rm_fy
        move.b  rm_edge_col(pc),d6
        subq.w  #2,d5
.el_lp: move.w  (a1)+,d0
        move.w  (a1)+,d1
        move.w  (a1),d2
        move.w  2(a1),d3
        bsr.w   fast_line_4planes
        dbf     d5,.el_lp
        move.w  (a1)+,d0
        move.w  (a1)+,d1
        move.w  rm_fx(pc),d2
        move.w  rm_fy(pc),d3
        bsr.w   fast_line_4planes

.rf_next:
        dbf     d7,.rf_lp
.rm_done:
        movem.l (sp)+,d0-d7/a0-a5
        rts

        even
mesh_faces_ptr: dc.l 0
mesh_face_cnt:  dc.w 0
rm_fx:          dc.w 0
rm_fy:          dc.w 0
rm_base_col:    dc.b 0
rm_edge_col:    dc.b 0
rm_nx:          dc.b 0
rm_ny:          dc.b 0
rm_nz:          dc.b 0,0

        section vec_fast,bss_p
        even
clip_in_poly:   ds.w 32*3
        section code,code
