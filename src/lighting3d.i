; ============================================================================
; src/lighting3d.i - Dynamiczny Dot-Product Flat Shading (68020+)
; ============================================================================
        section code,code

; Wyznacza lokalny wektor swiatla L' = R^T * L (raz na obiekt!)
; Wejscie: rot_mat (2.14), world_light [lx.w, ly.w, lz.w] (skala -128..127)
calc_local_light:
        movem.l d0-d3/a0-a2,-(sp)
        lea     rot_mat,a0
        lea     world_light(pc),a1
        lea     local_light,a2

        move.w  (a1),d1                 ; lx
        move.w  2(a1),d2                ; ly
        move.w  4(a1),d3                ; lz

        ; Lx' = m00*lx + m10*ly + m20*lz (transpozycja macierzy rotacji)
        move.w  (a0),d0
        muls.w  d1,d0
        move.l  d0,a3
        move.w  6(a0),d0
        muls.w  d2,d0
        add.l   d0,a3
        move.w  12(a0),d0
        muls.w  d3,d0
        add.l   d0,a3
        move.l  a3,d0
        asr.l   #8,d0
        asr.l   #6,d0
        move.w  d0,(a2)+

        ; Ly' = m01*lx + m11*ly + m21*lz
        move.w  2(a0),d0
        muls.w  d1,d0
        move.l  d0,a3
        move.w  8(a0),d0
        muls.w  d2,d0
        add.l   d0,a3
        move.w  14(a0),d0
        muls.w  d3,d0
        add.l   d0,a3
        move.l  a3,d0
        asr.l   #8,d0
        asr.l   #6,d0
        move.w  d0,(a2)+

        ; Lz' = m02*lx + m12*ly + m22*lz
        move.w  4(a0),d0
        muls.w  d1,d0
        move.l  d0,a3
        move.w  10(a0),d0
        muls.w  d2,d0
        add.l   d0,a3
        move.w  16(a0),d0
        muls.w  d3,d0
        add.l   d0,a3
        move.l  a3,d0
        asr.l   #8,d0
        asr.l   #6,d0
        move.w  d0,(a2)+

        movem.l (sp)+,d0-d3/a0-a2
        rts

; Oblicza kolor scianki na podstawie normalnej [nx.b, ny.b, nz.b] i base_color
; Wejscie: d0.b=nx, d1.b=ny, d2.b=nz (-128..127), d6.b=base_color (0,16,32,48...)
; Wyjscie: d6.b = finalny kolor AGA (base_color + 2..15)
shade_face_dot:
        movem.l d0-d3/a0,-(sp)
        lea     local_light,a0
        ext.w   d0
        ext.w   d1
        ext.w   d2
        muls.w  (a0)+,d0                ; nx * Lx'
        muls.w  (a0)+,d1                ; ny * Ly'
        muls.w  (a0)+,d2                ; nz * Lz'
        add.l   d1,d0
        add.l   d2,d0                   ; dot product (-16384..+16384)
        asr.l   #8,d0
        asr.l   #2,d0                   ; przeskaluj do -16..+16
        addq.w  #5,d0                   ; ambient + swiatlo kierunkowe
        cmp.w   #2,d0
        bge.s   .sh_min
        moveq   #2,d0
.sh_min:
        cmp.w   #15,d0
        ble.s   .sh_max
        moveq   #15,d0
.sh_max:
        add.b   d0,d6                   ; base_color + shade (2..15)
        movem.l (sp)+,d0-d3/a0
        rts

        even
world_light:    dc.w -64, 90, -70       ; swiatlo z gory-lewej-przodu
local_light:    ds.w 3
