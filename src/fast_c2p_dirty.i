; src/fast_c2p_dirty.i - Szybkie C2P tylko dla aktywnego pasa Y (8 bitplanow AGA)
        section code,code

c2p_dirty_aga:
        movem.l d0-d7/a0-a6,-(sp)
        move.w  cur_ymin(pc),d4
        cmp.w   prev_ymin(pc),d4
        ble.s   .y0
        move.w  prev_ymin(pc),d4
.y0:    subq.w  #2,d4
        bge.s   .y1
        moveq   #0,d4
.y1:    move.w  cur_ymax(pc),d5
        cmp.w   prev_ymax(pc),d5
        bge.s   .y2
        move.w  prev_ymax(pc),d5
.y2:    addq.w  #2,d5
        cmp.w   #255,d5
        ble.s   .y3
        move.w  #255,d5
.y3:    sub.w   d4,d5
        blt.w   .done

        move.w  d4,d0
        mulu.w  #320,d0
        move.l  d0,-(sp)                ; [sp+6] = offset chunky
        move.w  d4,d0
        mulu.w  #40,d0
        move.l  d0,-(sp)                ; [sp+2] = offset bpl
        move.w  d5,-(sp)                ; [sp+0] = rows - 1

        lea     c2p_exp(pc),a5
        move.l  #$0f0f0f0f,a6

        ; Pass 1: BPL1..BPL4
        lea     chunky_buf,a0
        add.l   6(sp),a0
        move.l  2(sp),d0
        move.l  draw_bpl1(pc),a1
        add.l   d0,a1
        move.l  draw_bpl2(pc),a2
        add.l   d0,a2
        move.l  draw_bpl3(pc),a3
        add.l   d0,a3
        move.l  draw_bpl4(pc),a4
        add.l   d0,a4
        move.w  (sp),d7
        bsr.w   c2p_p1_row

        ; Pass 2: BPL5..BPL8
        lea     chunky_buf,a0
        add.l   6(sp),a0
        move.l  2(sp),d0
        move.l  draw_bpl5(pc),a1
        add.l   d0,a1
        move.l  draw_bpl6(pc),a2
        add.l   d0,a2
        move.l  draw_bpl7(pc),a3
        add.l   d0,a3
        move.l  draw_bpl8(pc),a4
        add.l   d0,a4
        move.w  (sp),d7
        bsr.w   c2p_p2_row

        lea     10(sp),sp
.done:  movem.l (sp)+,d0-d7/a0-a6
        rts
