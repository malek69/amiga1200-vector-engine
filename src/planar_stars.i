; src/planar_stars.i - Planarne pole gwiazd 3D w Fast RAM (320x256, 4 bitplany)
        section code,code

draw_planar_stars_3d:
        movem.l d0-d7/a0-a3,-(sp)
        lea     stars_data(pc),a0
        lea     recip_table_32,a1
        lea     fast_bpl_buf,a2
        moveq   #STAR_CNT-1,d7

.ps_lp: move.w  (a0),d0                 ; sx
        move.w  2(a0),d1                ; sy
        move.w  4(a0),d2                ; sz
        subq.w  #4,d2                   ; predkosc lotu
        cmp.w   #32,d2
        bgt.s   .z_ok
        add.w   #460,d2
.z_ok:  move.w  d2,4(a0)
        addq.l  #6,a0

        move.l  (a1,d2.w*4),d3          ; inv_z
        ext.l   d0
        muls.l  d3,d0
        asr.l   #8,d0
        add.w   #160,d0                 ; px
        cmp.w   #319,d0
        bhi.s   .ps_nx

        ext.l   d1
        muls.l  d3,d1
        asr.l   #8,d1
        neg.w   d1
        add.w   #128,d1                 ; py
        cmp.w   #255,d1
        bhi.s   .ps_nx

        mulu.w  #40,d1
        move.w  d0,d4
        lsr.w   #3,d4
        add.w   d4,d1                   ; offset bajtu
        not.w   d0
        and.w   #7,d0                   ; numer bitu

        ; Bliskie gwiazdy (Z < 240) = kolor 15 (jasny), dalekie = kolor 7 (przygaszony)
        bset    d0,(a2,d1.l)            ; BPL1
        bset    d0,10240(a2,d1.l)       ; BPL2
        bset    d0,20480(a2,d1.l)       ; BPL3
        cmp.w   #240,d2
        bge.s   .ps_nx
        bset    d0,30720(a2,d1.l)       ; BPL4 (jasny blysk)
.ps_nx: dbf     d7,.ps_lp
        movem.l (sp)+,d0-d7/a0-a3
        rts
