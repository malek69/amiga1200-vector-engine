; ============================================================================
; src/clipper3d.i - 3D Near-Plane Polygon Clipper (Sutherland-Hodgman, Z>=24)
; Wejscie: a0 -> [count.w, x0.w, y0.w, z0.w, ...], a1 -> poly_scratch [count, sx, sy...]
; ============================================================================
Z_NEAR      equ 24
        section code,code

clip_and_project_poly:
        movem.l d0-d7/a0-a4,-(sp)
        move.w  (a0)+,d7                ; N wierzcholkow wejsciowych
        cmp.w   #3,d7
        blt.w   .cp_empty

        lea     clip_tmp_verts,a2       ; bufor wyjsciowy 3D po obcieciu
        moveq   #0,d6                   ; licznik wierzcholkow po obcieciu

        ; Pobierz ostatni wierzcholek jako punkt A (prev)
        move.w  d7,d0
        subq.w  #1,d0
        mulu.w  #6,d0
        move.w  (a0,d0.w),d1            ; ax
        move.w  2(a0,d0.w),d2           ; ay
        move.w  4(a0,d0.w),d3           ; az

        subq.w  #1,d7
.cp_lp:
        move.w  (a0)+,d4                ; bx
        move.w  (a0)+,d5                ; by
        move.w  (a0)+,a3                ; bz (w a3.w)

        ; Sprawdz czy A i B sa przed Z_NEAR
        cmp.w   #Z_NEAR,d3
        blt.s   .a_out

        ; --- A jest wewnatrz (az >= Z_NEAR) ---
        cmp.w   #Z_NEAR,a3
        blt.s   .a_in_b_out

        ; Oba wewnatrz -> dodaj B
        move.w  d4,(a2)+
        move.w  d5,(a2)+
        move.w  a3,(a2)+
        addq.w  #1,d6
        bra.s   .next_edge

.a_in_b_out:
        ; A wewnatrz, B na zewnatrz -> dodaj punkt przeciecia I
        bsr.w   .emit_intersect
        bra.s   .next_edge

.a_out:
        cmp.w   #Z_NEAR,a3
        blt.s   .next_edge              ; oba na zewnatrz -> pomin

        ; A na zewnatrz, B wewnatrz -> dodaj punkt przeciecia I oraz B
        bsr.w   .emit_intersect
        move.w  d4,(a2)+
        move.w  d5,(a2)+
        move.w  a3,(a2)+
        addq.w  #1,d6

.next_edge:
        move.w  d4,d1                   ; A = B
        move.w  d5,d2
        move.w  a3,d3
        dbf     d7,.cp_lp

        ; Projekcja obcietego wielokata 3D -> 2D (poly_scratch)
        cmp.w   #3,d6
        blt.s   .cp_empty

        move.w  d6,(a1)+                ; zapisz count do poly_scratch
        lea     clip_tmp_verts,a2
        lea     recip_table_32,a4
        subq.w  #1,d6
.pr_lp:
        move.w  (a2)+,d0                ; X
        move.w  (a2)+,d1                ; Y
        move.w  (a2)+,d3                ; Z (>= Z_NEAR)
        cmp.w   #1024,d3
        ble.s   .pz_ok
        move.w  #1024,d3
.pz_ok: move.l  (a4,d3.w*4),d2          ; inv_z

        ext.l   d0
        muls.l  d2,d0
        asr.l   #8,d0
        add.w   #160,d0
        cmp.w   #-512,d0
        bge.s   .cx_ok1
        move.w  #-512,d0
.cx_ok1: cmp.w  #832,d0
        ble.s   .cx_ok2
        move.w  #832,d0
.cx_ok2:
        move.w  d0,(a1)+                ; sx

        ext.l   d1
        muls.l  d2,d1
        asr.l   #8,d1
        asr.l   #1,d1
        neg.w   d1
        add.w   #128,d1
        move.w  d1,(a1)+                ; sy
        dbf     d6,.pr_lp

        movem.l (sp)+,d0-d7/a0-a4
        moveq   #1,d0                   ; zwrot: wielokat widoczny
        rts

.cp_empty:
        clr.w   (a1)
        movem.l (sp)+,d0-d7/a0-a4
        moveq   #0,d0                   ; zwrot: wielokat odrzucony
        rts

; Interpolacja przeciecia odcinka AB z plaszczyzna Z = Z_NEAR
; Wejscie: (d1,d2,d3)=A, (d4,d5,a3)=B, a2=wyjscie
.emit_intersect:
        movem.l d0-d5,-(sp)
        move.w  a3,d0
        sub.w   d3,d0                   ; dz = bz - az
        beq.s   .ei_flat
        move.w  #Z_NEAR,d4
        sub.w   d3,d4                   ; t_num = Z_NEAR - az
        swap    d4
        clr.w   d4
        ext.l   d0
        divs.l  d0,d4                   ; t (16.16)

        ; ix = ax + ((bx - ax) * t) >> 16
        move.w  12(sp),d0               ; bx
        sub.w   d1,d0                   ; bx - ax
        ext.l   d0
        muls.l  d4,d0
        swap    d0
        add.w   d1,d0
        move.w  d0,(a2)+

        ; iy = ay + ((by - ay) * t) >> 16
        move.w  16(sp),d0               ; by
        sub.w   d2,d0                   ; by - ay
        ext.l   d0
        muls.l  d4,d0
        swap    d0
        add.w   d2,d0
        move.w  d0,(a2)+

        move.w  #Z_NEAR,(a2)+
        addq.w  #1,d6
        movem.l (sp)+,d0-d5
        rts
.ei_flat:
        move.w  d1,(a2)+
        move.w  d2,(a2)+
        move.w  #Z_NEAR,(a2)+
        addq.w  #1,d6
        movem.l (sp)+,d0-d5
        rts

        section vec_fast,bss_p
        even
clip_tmp_verts: ds.w 16*3
