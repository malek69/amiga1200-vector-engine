        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0026
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    $00680000
        dc.w    _n-ws,_c-ws,_i-ws,0,0,0,0
_n:     dc.b    "VectorEngine3D AGA v2.0.3",0
_c:     dc.b    "malek69 (2026)",0
_i:     dc.b    "AGA 640x480 3D Vector Engine",0
_e:     dc.b    "VECTOR_ENGINE",0
        even
rl:     dc.l    0
hb:     dcb.l   32,0
_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        move.l  4.w,a6
        lea     s_opn(pc),a0
        move.w  #-552,d0
        bsr.w   put_j
        lea     s_rts(pc),a0
        move.w  #-414,d0
        bsr.w   put_j
        move.w  #-132,d0
        bsr.w   put_j
        move.w  #-138,d0
        bsr.w   put_j
        lea     s_sup(pc),a0
        move.w  #-30,d0
        bsr.w   put_j
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #$00100000,a1
        jsr     8(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #$00100000,a0
        cmp.l   #$000003f3,(a0)+
        bne.w   .ex
        addq.l  #4,a0
        move.l  (a0)+,d6
        addq.l  #8,a0
        move.l  #$00040000,d3
        lea     ws(pc),a1
        move.l  $20(a1),d4
        lea     hb(pc),a3
        move.w  d6,d7
        subq.w  #1,d7
.al:    move.l  (a0)+,d0
        move.l  d0,d1
        and.l   #$3fffffff,d1
        lsl.l   #2,d1
        add.l   #16,d1
        and.l   #$fffffff0,d1
        btst    #30,d0
        beq.s   .fa
        move.l  d3,(a3)+
        add.l   d1,d3
        bra.s   .an
.fa:    move.l  d4,(a3)+
        add.l   d1,d4
.an:    dbf     d7,.al
        lea     hb(pc),a3
        moveq   #0,d5
.hl:    cmp.w   d6,d5
        bhs.s   .rn
        move.l  (a0)+,d0
        and.l   #$0000ffff,d0
        cmp.w   #$03e9,d0
        beq.s   .cd
        cmp.w   #$03ea,d0
        beq.s   .cd
        cmp.w   #$03eb,d0
        beq.s   .db
        cmp.w   #$03ec,d0
        beq.s   .dr
        cmp.w   #$03f2,d0
        bne.s   .hl
        addq.w  #1,d5
        bra.s   .hl
.cd:    move.l  (a0)+,d1
        move.l  (a3,d5.w*4),a1
        tst.l   d1
        beq.s   .hl
.cl:    move.l  (a0)+,(a1)+
        subq.l  #1,d1
        bne.s   .cl
        bra.s   .hl
.db:    move.l  (a0)+,d1
        move.l  (a3,d5.w*4),a1
        tst.l   d1
        beq.s   .hl
.zb:    clr.l   (a1)+
        subq.l  #1,d1
        bne.s   .zb
        bra.s   .hl
.dr:    move.l  (a0)+,d1
        beq.s   .hl
        move.l  (a0)+,d2
        move.l  (a3,d2.w*4),d2
        move.l  (a3,d5.w*4),a1
.rl:    move.l  (a0)+,d4
        add.l   d2,(a1,d4.l)
        subq.l  #1,d1
        bne.s   .rl
        bra.s   .dr
.rn:    move.l  rl(pc),a2
        jsr     84(a2)
        move.l  hb(pc),a0
        jsr     (a0)
.ex:    pea     0.w
        move.l  rl(pc),a0
        jmp     4(a0)
put_j:  move.w  #$4ef9,(a6,d0.w)
        move.l  a0,2(a6,d0.w)
        rts
s_opn:  move.l  #$1400,d0
s_rts:  rts
s_sup:  moveq   #0,d0
        rts
        end
