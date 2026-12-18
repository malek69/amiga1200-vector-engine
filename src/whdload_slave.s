        machine 68020
        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0036
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    $00700000
        dc.w    _n-ws,_c-ws,_i-ws,0
        dc.l    0
        dc.w    0,0
_n:     dc.b    "{DEMO_TITLE}",0
_c:     dc.b    "malek69 {DEMO_CREDITS} Gemini AI (2026)",0
_i:     dc.b    "AGA 640x480 | Clean Paula DMA Audio",10,"THEA1200 / Amiga 1200 WHDLoad Release",10,"Press Fire / LMB / ESC to Exit",0
_e:     dc.b    "{EXE_NAME}",0
        even
rl:     dc.l    0
hb:     dcb.l   8,0
cur_bpl_base: dc.l $00040000
vbl_fn: dc.l    0
vbl_dat: dc.l   0

_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        ; ExecBase ($1000)
        lea     $1000.w,a6
        move.l  a6,4.w
        move.w  #$0003,296(a6)
        lea     s_sup(pc),a0
        move.w  #-30,d0
        bsr.w   put_j
        lea     s_rts(pc),a0
        move.w  #-132,d0
        bsr.w   put_j
        move.w  #-138,d0
        bsr.w   put_j
        move.w  #-414,d0
        bsr.w   put_j
        lea     s_opn(pc),a0
        move.w  #-552,d0
        bsr.w   put_j
        lea     s_addint(pc),a0
        move.w  #-168,d0
        bsr.w   put_j
        lea     s_remint(pc),a0
        move.w  #-174,d0
        bsr.w   put_j
        ; GfxBase ($1400)
        lea     $1400.w,a6
        lea     s_cop(pc),a0
        move.l  a0,38(a6)
        lea     s_rts(pc),a0
        move.w  #-66,d0
        bsr.w   put_j
        move.w  #-222,d0
        bsr.w   put_j
        move.w  #-456,d0
        bsr.w   put_j
        move.w  #-462,d0
        bsr.w   put_j
        move.w  #-888,d0
        bsr.w   put_j
        lea     s_tof(pc),a0
        move.w  #-270,d0
        bsr.w   put_j
        lea     s_rgb(pc),a0
        move.w  #-882,d0
        bsr.w   put_j
        ; IntBase ($1800)
        lea     $1800.w,a6
        lea     s_rts(pc),a0
        move.w  #-66,d0
        bsr.w   put_j
        move.w  #-378,d0
        bsr.w   put_j
        move.w  #-390,d0
        bsr.w   put_j
        move.w  #-774,d0
        bsr.w   put_j
        lea     s_scr(pc),a0
        move.w  #-612,d0
        bsr.w   put_j
        lea     s_asb(pc),a0
        move.w  #-768,d0
        bsr.w   put_j
        lea     s_csb(pc),a0
        move.w  #-780,d0
        bsr.w   put_j
        ; Wyczysc oba bufory ekranu w Chip RAM ($00040000..$000D6000)
        lea     $00040000,a0
        move.l  #(614400/4)-1,d0
.cl_ch: clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .cl_ch
        ; Uruchom Copperliste 640x480 PAL Interlaced AGA ($8214 + BPL1MOD=80)
        bsr.w   init_pal640x480_cop
        ; Zaladuj EXE do ExpMem+$10000
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #$00010000,a1
        jsr     8(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #$00010000,a0
        cmp.l   #$000003f3,(a0)+
        bne.w   .ex
        addq.l  #4,a0
        move.l  (a0)+,d6
        addq.l  #8,a0
        move.l  #$000E0000,d3
        lea     ws(pc),a1
        move.l  $20(a1),d4
        add.l   #$00100000,d4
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
        jsr     56(a2)
        move.l  hb(pc),a0
        jsr     (a0)
.ex:    pea     -1.w
        move.l  rl(pc),a0
        jmp     4(a0)

put_j:  move.w  #$4ef9,(a6,d0.w)
        move.l  a0,2(a6,d0.w)
        rts
s_opn:  move.b  (a1),d0
        cmp.b   #'g',d0
        beq.s   .og
        cmp.b   #'i',d0
        beq.s   .oi
        move.l  #$1000,d0
        rts
.og:    move.l  #$1400,d0
        rts
.oi:    move.l  #$1800,d0
        rts
s_sup:  moveq   #0,d0
s_rts:  rts
s_tof:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   s_tof
        rts

s_addint:
        lea     vbl_dat(pc),a0
        move.l  14(a1),(a0)
        lea     vbl_fn(pc),a0
        move.l  18(a1),(a0)
        lea     vbl_isr(pc),a0
        movec   vbr,a2
        move.l  a0,$6c(a2)
        move.w  #$c020,$dff09a
        rts
s_remint:
        move.w  #$0020,$dff09a
        lea     vbl_fn(pc),a0
        clr.l   (a0)
        rts

; VBL 50Hz: przelacza polobrazy parzysty/nieparzysty (+80B) dla 640x480 Interlaced PAL
vbl_isr:
        movem.l d0-d2/a0-a2/a5-a6,-(sp)
        lea     $dff000,a5
        move.w  $01e(a5),d0
        btst    #5,d0
        beq.s   .v_dn
        move.l  cur_bpl_base(pc),d1
        move.w  $004(a5),d0             ; VPOSR bit 15 = LOF (Long Frame = parzyste linie)
        bmi.s   .even_f
        add.l   #80,d1                  ; nieparzyste linie (+80 bajtow)
.even_f:
        lea     $0003f02a,a2
        moveq   #7,d2
.vp_lp: move.w  d1,4(a2)
        swap    d1
        move.w  d1,(a2)
        swap    d1
        add.l   #38400,d1
        addq.l  #8,a2
        dbf     d2,.vp_lp
        move.l  vbl_fn(pc),d0
        beq.s   .v_clr
        move.l  d0,a0
        move.l  vbl_dat(pc),a1
        jsr     (a0)
.v_clr: move.w  #$0020,$dff09c
.v_dn:  movem.l (sp)+,d0-d2/a0-a2/a5-a6
        rte

s_scr:  lea     $2000.w,a0
        lea     $2100.w,a1
        move.l  a1,44+36(a0)
        move.l  #$2000,d0
        rts

s_asb:  tst.l   d0
        beq.s   .b1
        lea     $2200.w,a0
        lea     $2220.w,a1
        move.l  a1,(a0)
        move.l  #$00040000,d1
        bsr.s   .fill_bm
        move.l  #$2200,d0
        rts
.b1:    lea     $2260.w,a0
        lea     $2280.w,a1
        move.l  a1,(a0)
        move.l  #$0008b000,d1
        bsr.s   .fill_bm
        move.l  #$2260,d0
        rts
.fill_bm:
        move.w  #80,(a1)
        move.w  #480,2(a1)
        move.b  #8,5(a1)
        lea     8(a1),a2
        moveq   #7,d2
.bm_lp: move.l  d1,(a2)+
        add.l   #38400,d1
        dbf     d2,.bm_lp
        rts

s_csb:  move.l  (a1),a0
        move.l  8(a0),d0
        lea     cur_bpl_base(pc),a2
        move.l  d0,(a2)
        lea     8(a0),a0
        lea     $0003f02a,a2
        moveq   #7,d0
.cs_lp: move.l  (a0)+,d1
        move.w  d1,4(a2)
        swap    d1
        move.w  d1,(a2)
        addq.l  #8,a2
        dbf     d0,.cs_lp
        moveq   #1,d0
        rts

s_rgb:  movem.l d2-d5/a2,-(sp)
        lea     $dff000,a2
        move.w  (a1)+,d2
        move.w  (a1)+,d3
        subq.w  #1,d2
        bmi.s   .rgb_dn
.rgb_lp:
        move.w  d3,d4
        and.w   #$00e0,d4
        lsl.w   #8,d4
        move.w  d4,$106(a2)
        move.b  (a1),d0
        addq.l  #4,a1
        move.b  (a1),d1
        addq.l  #4,a1
        move.b  (a1),d5
        addq.l  #4,a1
        move.w  d0,d4
        and.w   #$00f0,d4
        lsl.w   #4,d4
        move.w  d1,d0
        and.w   #$00f0,d0
        or.w    d0,d4
        move.w  d5,d0
        lsr.w   #4,d0
        and.w   #$000f,d0
        or.w    d0,d4
        move.w  d3,d0
        and.w   #$001f,d0
        add.w   d0,d0
        move.w  d4,$180(a2,d0.w)
        addq.w  #1,d3
        dbf     d2,.rgb_lp
.rgb_dn:
        move.w  #$0c20,$106(a2)
        movem.l (sp)+,d2-d5/a2
        moveq   #1,d0
        rts

; Standardowy PAL 15kHz 640x480 Interlaced AGA ($8214 + BPL1MOD=80 + FMODE=3)
init_pal640x480_cop:
        lea     $0003f000,a0
        move.l  #$01fc0000,(a0)+        ; $00: FMODE = 3
        move.l  #$01008214,(a0)+        ; $04: BPLCON0 = 8 bpl, HIRES + LACE (640x480 PAL!)
        move.l  #$008e2c81,(a0)+        ; $08: DIWSTRT = standard PAL
        move.l  #$00902cc1,(a0)+        ; $0C: DIWSTOP = standard PAL (480 linii z LACE!)
        move.l  #$0092003c,(a0)+        ; $10: DDFSTRT = 640px
        move.l  #$009400d4,(a0)+        ; $14: DDFSTOP = 80 B/line
        move.l  #$01020000,(a0)+        ; $18: BPLCON1 = 0
        move.l  #$01040224,(a0)+        ; $1C: BPLCON2 = $0224
        move.l  #$01080050,(a0)+        ; $20: BPL1MOD = 80 (skok co 2. linie w LACE!)
        move.l  #$010a0050,(a0)+        ; $24: BPL2MOD = 80
        ; 8 par BPLxPTH / BPLxPTL pod $0003F028 (high word pod $0003F02A)
        move.w  #$00e0,d0
        move.l  #$00040000,d1
        moveq   #7,d2
.cp_lp: move.w  d0,(a0)+
        swap    d1
        move.w  d1,(a0)+
        addq.w  #2,d0
        move.w  d0,(a0)+
        swap    d1
        move.w  d1,(a0)+
        addq.w  #2,d0
        add.l   #38400,d1
        dbf     d2,.cp_lp
        move.l  #$fffffffe,(a0)+
        lea     $dff000,a1
        move.l  #$0003f000,$080(a1)
        move.w  d0,$088(a1)
        move.w  #$8380,$096(a1)
        rts

s_cop:  dc.l    $0003f000,$fffffffe
        end
