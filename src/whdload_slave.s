section code,code
moveq #-1,d0
rts
ws:
dc.l ws_end-ws
dc.b "WHDLOADS"
dc.w 17
dc.w $0026
dc.l $00100000
dc.l 0
dc.w _start-ws
dc.w 0
dc.w 0
dc.b 0,$59
dc.l $00680000
dc.w _n-ws,_c-ws,_i-ws
dc.w 0
dc.l 0
dc.w 0
dc.w _cfg-ws
_n: dc.b "Vector Engine 3D AGA",0
_c: dc.b "2026 Malek69",0
_i: dc.b "AGA 640x480 3D Demo",0
_cfg: dc.b 0
_exe: dc.b "VECTOR_ENGINE",0
even
_start:
lea _resload(pc),a1
move.l a0,(a1)
move.l a0,a2
lea _chip(pc),a1
move.l #$2000,(a1)
lea ws(pc),a0
move.l 32(a0),d0
lea _fast(pc),a1
move.l d0,(a1)
move.l d0,a1
add.l #$300000,a1
lea _buf(pc),a3
move.l a1,(a3)
lea _exe(pc),a0
jsr 8(a2)
move.l _buf(pc),a4
cmp.l #$03f3,(a4)+
bne.w _fail
.sl: move.l (a4)+,d0
beq.s .ld
lsl.l #2,d0
add.l d0,a4
bra.s .sl
.ld: move.l (a4)+,d4
move.l (a4)+,d5
move.l (a4)+,d6
cmp.l #32,d4
bhi.w _fail
lea hb(pc),a5
move.l d5,d7
.al: cmp.l d6,d7
bgt.s .ad
move.l (a4)+,d0
move.l d0,d1
and.l #$3fffffff,d0
lsl.l #2,d0
addq.l #8,d0
and.l #$fffffff8,d0
btst #30,d1
bne.s .ac
lea _fast(pc),a0
bra.s .da
.ac: lea _chip(pc),a0
.da: move.l (a0),d2
move.l d2,0(a5,d7.w*4)
add.l d0,(a0)
addq.l #1,d7
bra.s .al
.ad: moveq #0,d7
lea hb(pc),a5
.ph: cmp.l d6,d7
bgt.w .run
move.l (a4)+,d0
and.l #$3fffffff,d0
cmp.l #$03e9,d0
beq.s .cp
cmp.l #$03ea,d0
beq.s .cp
cmp.l #$03eb,d0
beq.s .cl
cmp.l #$03ec,d0
beq.s .rl
cmp.l #$03f2,d0
beq.s .eh
bra.w _fail
.cp: move.l (a4)+,d1
move.l 0(a5,d7.w*4),a0
tst.l d1
beq.s .ph
subq.l #1,d1
.cpl: move.l (a4)+,(a0)+
dbf d1,.cpl
bra.s .ph
.cl: move.l (a4)+,d1
move.l 0(a5,d7.w*4),a0
tst.l d1
beq.s .ph
subq.l #1,d1
.cll: clr.l (a0)+
dbf d1,.cll
bra.s .ph
.rl: move.l 0(a5,d7.w*4),a0
.rb: move.l (a4)+,d1
beq.s .ph
move.l (a4)+,d2
move.l 0(a5,d2.w*4),d3
subq.l #1,d1
.ro: move.l (a4)+,d0
add.l d3,0(a0,d0.l)
dbf d1,.ro
bra.s .rb
.eh: addq.l #1,d7
bra.w .ph
.run: move.l _resload(pc),a2
jsr 84(a2)
lea hb(pc),a5
move.l (a5),a0
jsr (a0)
move.l _resload(pc),a2
pea 0.w
move.l (sp)+,-(sp)
pea 0.w
jmp 4(a2)
_fail: move.l _resload(pc),a2
pea -1.w
jmp 4(a2)
even
_resload: dc.l 0
_buf: dc.l 0
_chip: dc.l 0
_fast: dc.l 0
hb: ds.l 32
ws_end:
end
