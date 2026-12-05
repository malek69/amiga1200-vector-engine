; src/dirty_c2p.i - Lekki Dirty-Rect wrapper dla Fast Clear i C2P (55 linii)
        section code,code

dirty_reset_frame:
        move.w  cur_ymin(pc),prev_ymin
        move.w  cur_ymax(pc),prev_ymax
        move.w  #255,cur_ymin
        move.w  #0,cur_ymax
        rts

dirty_update_poly:
        movem.l d0-d2/a0,-(sp)
        lea     poly_scratch,a0
        move.w  (a0)+,d2
        subq.w  #1,d2
        blt.s   .du_done
.du_lp: addq.l  #2,a0
        move.w  (a0)+,d0
        tst.w   d0
        bge.s   .y0
        moveq   #0,d0
.y0:    cmp.w   #255,d0
        ble.s   .y1
        move.w  #255,d0
.y1:    cmp.w   cur_ymin(pc),d0
        bge.s   .mx
        move.w  d0,cur_ymin
.mx:    cmp.w   cur_ymax(pc),d0
        ble.s   .nx
        move.w  d0,cur_ymax
.nx:    dbf     d2,.du_lp
.du_done:
        movem.l (sp)+,d0-d2/a0
        rts

clear_dirty_chunky:
        movem.l d0-d5/a0,-(sp)
        move.w  cur_ymin(pc),d4
        cmp.w   prev_ymin(pc),d4
        ble.s   .s1
        move.w  prev_ymin(pc),d4
.s1:    subq.w  #2,d4
        bge.s   .s2
        moveq   #0,d4
.s2:    move.w  cur_ymax(pc),d5
        cmp.w   prev_ymax(pc),d5
        bge.s   .s3
        move.w  prev_ymax(pc),d5
.s3:    addq.w  #2,d5
        cmp.w   #255,d5
        ble.s   .s4
        move.w  #255,d5
.s4:    sub.w   d4,d5
        blt.s   .done
        lea     chunky_buf,a0
        mulu.w  #320,d4
        add.l   d4,a0
        moveq   #0,d0
.row:   moveq   #19,d1
.col:   move.l  d0,(a0)+
        move.l  d0,(a0)+
        move.l  d0,(a0)+
        move.l  d0,(a0)+
        dbf     d1,.col
        dbf     d5,.row
.done:  movem.l (sp)+,d0-d5/a0
        rts

        even
cur_ymin:   dc.w 0
cur_ymax:   dc.w 255
prev_ymin:  dc.w 0
prev_ymax:  dc.w 255
