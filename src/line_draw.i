; ============================================================================
; src/line_draw.i - Szybki Bresenham 68020+ w Chunky RAM z obcinaniem 320x256
; Wejscie: d0.w=x0, d1.w=y0, d2.w=x1, d3.w=y1, d6.b=kolor
; ============================================================================
        section code,code

draw_line_2d:
        movem.l d0-d7/a0,-(sp)

; --- Obcinanie Cohen-Sutherland (0..319 x 0..255) ---
.clip_lp:
        moveq   #0,d4                   ; outcode0
        tst.w   d0
        bge.s   .c0_r
        or.w    #1,d4
.c0_r:  cmp.w   #319,d0
        ble.s   .c0_t
        or.w    #2,d4
.c0_t:  tst.w   d1
        bge.s   .c0_b
        or.w    #4,d4
.c0_b:  cmp.w   #127,d1
        ble.s   .c1_s
        or.w    #8,d4

.c1_s:  moveq   #0,d5                   ; outcode1
        tst.w   d2
        bge.s   .c1_r
        or.w    #1,d5
.c1_r:  cmp.w   #319,d2
        ble.s   .c1_t
        or.w    #2,d5
.c1_t:  tst.w   d3
        bge.s   .c1_b
        or.w    #4,d5
.c1_b:  cmp.w   #127,d3
        ble.s   .c_chk
        or.w    #8,d5

.c_chk: move.w  d4,d7
        or.w    d5,d7
        beq.w   .clip_accept            ; oba punkty wewnatrz ekranu!
        move.w  d4,d7
        and.w   d5,d7
        bne.w   .line_done              ; oba punkty po tej samej stronie poza ekranem

        move.w  d4,d7
        bne.s   .has_out
        move.w  d5,d7
.has_out:
        ; Wylicz punkt przeciecia z krawedzia
        btst    #3,d7                   ; y > 255
        beq.s   .t_top
        move.w  #127,a0
        bra.s   .clip_y
.t_top: btst    #2,d7                   ; y < 0
        beq.s   .t_rgt
        move.w  #0,a0
.clip_y:
        move.w  d2,d4
        sub.w   d0,d4                   ; dx
        move.w  a0,d5
        sub.w   d1,d5                   ; y_new - y0
        muls.w  d5,d4
        move.w  d3,d5
        sub.w   d1,d5                   ; dy
        beq.w   .line_done
        divs.w  d5,d4
        add.w   d0,d4                   ; x_new
        move.w  a0,d5                   ; y_new
        bra.s   .upd_pt

.t_rgt: btst    #1,d7                   ; x > 319
        beq.s   .t_lft
        move.w  #319,a0
        bra.s   .clip_x
.t_lft: move.w  #0,a0                   ; x < 0
.clip_x:
        move.w  d3,d5
        sub.w   d1,d5                   ; dy
        move.w  a0,d4
        sub.w   d0,d4                   ; x_new - x0
        muls.w  d4,d5
        move.w  d2,d4
        sub.w   d0,d4                   ; dx
        beq.w   .line_done
        divs.w  d4,d5
        add.w   d1,d5                   ; y_new
        move.w  a0,d4                   ; x_new

.upd_pt:
        cmp.w   d7,d4                   ; sprawdz ktory punkt aktualizujemy
        ; Sprawdz ponownie pierwotny outcode0
        tst.w   d0
        blt.s   .set_p0
        cmp.w   #319,d0
        bgt.s   .set_p0
        tst.w   d1
        blt.s   .set_p0
        cmp.w   #127,d1
        bgt.s   .set_p0
        move.w  d4,d2
        move.w  d5,d3
        bra.w   .clip_lp
.set_p0:
        move.w  d4,d0
        move.w  d5,d1
        bra.w   .clip_lp

; --- Rysowanie Bresenham ---
.clip_accept:
        lea     chunky_buf,a0
        move.w  d1,d4
        mulu.w  #320,d4
        add.l   d4,a0
        add.w   d0,a0                   ; a0 = adres piksela startowego (x0, y0)

        moveq   #1,d4                   ; sx = +1
        sub.w   d0,d2                   ; dx = x1 - x0
        bge.s   .dx_pos
        neg.w   d2
        moveq   #-1,d4                  ; sx = -1
.dx_pos:
        move.w  #320,d5                 ; sy = +320
        sub.w   d1,d3                   ; dy = y1 - y0
        bge.s   .dy_pos
        neg.w   d3
        move.w  #-320,d5                ; sy = -320
.dy_pos:
        cmp.w   d3,d2
        blt.s   .steep_y

        ; Os dominujaca X (dx >= dy)
        move.w  d2,d7                   ; licznik = dx
        move.w  d2,d0
        lsr.w   #1,d0                   ; err = dx / 2
.lx_lp: move.b  d6,(a0)
        add.w   d4,a0
        sub.w   d3,d0
        bge.s   .lx_nx
        add.w   d2,d0
        add.w   d5,a0
.lx_nx: dbf     d7,.lx_lp
        bra.s   .line_done

.steep_y:
        ; Os dominujaca Y (dy > dx)
        move.w  d3,d7                   ; licznik = dy
        move.w  d3,d0
        lsr.w   #1,d0                   ; err = dy / 2
.ly_lp: move.b  d6,(a0)
        add.w   d5,a0
        sub.w   d2,d0
        bge.s   .ly_nx
        add.w   d3,d0
        add.w   d4,a0
.ly_nx: dbf     d7,.ly_lp

.line_done:
        movem.l (sp)+,d0-d7/a0
        rts
