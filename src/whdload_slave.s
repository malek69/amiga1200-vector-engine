; VectorEngine3D v2.0.3 - Clean WHDLoad v17 Slave (Zero-ROM / THEA1200)
resload_Abort       = 4
resload_LoadFile    = 20
resload_FlushCache  = 56
TDREASON_OK         = 0

        SECTION SLAVE,CODE
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0026
        dc.l    $00200000,0
        dc.w    _start-ws,_dir-ws,0
        dc.b    0,$59
        dc.l    $00780000
        dc.w    _name-ws,_copy-ws,_info-ws,0
        dc.l    0
        dc.w    0,0

_name:  dc.b    "Vector Engine 3D AGA",0
_copy:  dc.b    "2026 Malek69",0
_info:  dc.b    "AGA 640x480 3D Demo (v2.0.3)",0
_dir:   dc.b    0
_exe:   dc.b    "VECTOR_ENGINE",0
        even

_start: lea     _resload(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        lea     $00008000,a6
        move.l  a6,$4.w
        lea     -702(a6),a0
        lea     _lvo_nop(pc),a1
        move.w  #(702/6)-1,d0
.fl:    move.w  #$4ef9,(a0)+
        move.l  a1,(a0)+
        dbf     d0,.fl
        lea     _lvo_alloc(pc),a1
        move.l  a1,-198+2(a6)
        move.l  a1,-684+2(a6)
        lea     _lvo_zero(pc),a1
        move.l  a1,-552+2(a6)

        lea     ws(pc),a0
        move.l  $20(a0),d4
        move.l  d4,a5
        add.l   #$00600000,a5
        lea     _exe(pc),a0
        move.l  a5,a1
        jsr     resload_LoadFile(a2)

        move.l  a5,a0
        cmp.l   #$000003f3,(a0)+
        bne.w   .exit
        addq.l  #4,a0
        move.l  (a0)+,d7
        addq.l  #8,a0
        lea     _ht(pc),a3
        move.l  #$00020000,d2
        move.l  d4,d3
        move.w  d7,d1
        subq.w  #1,d1
.ah:    move.l  (a0)+,d0
        move.l  d0,d5
        and.l   #$3fffffff,d0
        lsl.l   #2,d0
        add.l   #15,d0
        and.l   #$fffffff0,d0
        btst    #30,d5
        bne.s   .chip
        move.l  d3,(a3)+
        add.l   d0,d3
        bra.s   .na
.chip:  move.l  d2,(a3)+
        add.l   d0,d2
.na:    dbf     d1,.ah
        lea     _cp(pc),a1
        move.l  d2,(a1)
        lea     _fp(pc),a1
        move.l  d3,(a1)

        lea     _ht(pc),a3
        moveq   #0,d6
.pl:    cmp.l   d7,d6
        bge.s   .run
        move.l  (a0)+,d0
        and.l   #$3fffffff,d0
        cmp.l   #$000003e9,d0
        beq.s   .cp
        cmp.l   #$000003ea,d0
        beq.s   .cp
        cmp.l   #$000003eb,d0
        beq.s   .bs
        cmp.l   #$000003ec,d0
        beq.s   .rl
        cmp.l   #$000003f2,d0
        bne.s   .pl
        addq.l  #1,d6
        bra.s   .pl
.cp:    move.l  (a0)+,d1
        move.w  d6,d0
        lsl.w   #2,d0
        move.l  (a3,d0.w),a1
        subq.l  #1,d1
        bmi.s   .pl
.cpl:   move.l  (a0)+,(a1)+
        subq.l  #1,d1
        bpl.s   .cpl
        bra.s   .pl
.bs:    move.l  (a0)+,d1
        move.w  d6,d0
        lsl.w   #2,d0
        move.l  (a3,d0.w),a1
        subq.l  #1,d1
        bmi.s   .pl
.bsl:   clr.l   (a1)+
        subq.l  #1,d1
        bpl.s   .bsl
        bra.s   .pl
.rl:    move.w  d6,d0
        lsl.w   #2,d0
        move.l  (a3,d0.w),a1
.rlb:   move.l  (a0)+,d1
        beq.s   .pl
        move.l  (a0)+,d0
        lsl.w   #2,d0
        move.l  (a3,d0.w),d2
        subq.l  #1,d1
.rlo:   move.l  (a0)+,d0
        add.l   d2,(a1,d0.l)
        subq.l  #1,d1
        bpl.s   .rlo
        bra.s   .rlb

.run:   move.l  _resload(pc),a2
        jsr     resload_FlushCache(a2)
        lea     _ht(pc),a3
        move.l  (a3),a1
        sub.l   a0,a0
        moveq   #0,d0
        jsr     (a1)
.exit:  move.l  _resload(pc),a2
        pea     TDREASON_OK.w
        jmp     resload_Abort(a2)

_lvo_nop:   rts
_lvo_zero:  moveq #0,d0
            rts
_lvo_alloc: move.l d0,d2
            add.l #15,d2
            and.l #$fffffff0,d2
            btst #1,d1
            bne.s .ac
            lea _fp(pc),a0
            move.l (a0),d0
            add.l d2,(a0)
            bra.s .acl
.ac:        lea _cp(pc),a0
            move.l (a0),d0
            add.l d2,(a0)
.acl:       btst #16,d1
            beq.s .ad
            move.l d0,a0
            lsr.l #2,d2
            subq.l #1,d2
            bmi.s .ad
.aclp:      clr.l (a0)+
            subq.l #1,d2
            bpl.s .aclp
.ad:        rts

        even
_resload: dc.l 0
_cp:      dc.l 0
_fp:      dc.l 0
_ht:      dcb.l 32,0
ws_end:   END
