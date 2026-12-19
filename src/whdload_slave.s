	section code,code
ws:	moveq	#-1,d0
	rts
	dc.b	"WHDLOADS"
	dc.w	17,$0036
	dc.l	$00200000,0
	dc.w	_start-ws,0,0
	dc.b	0,$59
	dc.l	$00680000
	dc.w	_n-ws,_c-ws,_i-ws,0
	dc.l	0
	dc.w	0,0
_n:	dc.b	"Vector Engine 3D AGA",0
_c:	dc.b	"2026 Malek69",0
_i:	dc.b	"AGA 640x480 3D Demo",0
_e:	dc.b	"VECTOR_ENGINE",0
	even
_start:	lea	rl(pc),a1
	move.l	a0,(a1)
	move.l	a0,a2
	lea	$00040000,a0
	move.l	#(1769472/4)-1,d0
.clc:	clr.l	(a0)+
	subq.l	#1,d0
	bpl.s	.clc
	move.l	#$00040000,d3
	lea	ws(pc),a1
	move.l	$20(a1),d4
	move.l	d4,d5
	add.l	#$00580000,d5
	lea	hb(pc),a3
	move.l	a3,a4
	move.l	d4,(a3)+
	add.l	#$00001870,d4
	move.l	d4,(a3)+
	add.l	#$00001410,d4
	move.l	d3,(a3)+
	add.l	#$00003c40,d3
	move.l	d3,(a3)+
	add.l	#$00000080,d3
	move.l	d3,(a3)+
	add.l	#$00096000,d3
	move.l	d4,(a3)+
	add.l	#$00002770,d4
	move.l	d4,(a3)+
	add.l	#$00000020,d4
	move.l	d4,(a3)+
	add.l	#$00002020,d4
	move.l	d4,(a3)+
	add.l	#$000e2010,d4
	move.l	#$00001864,d0
	move.l	#$00000040,d1
	lea	_e(pc),a0
	move.l	0(a4),a1
	jsr	76(a2)
	move.l	#$00001408,d0
	move.l	#$00001bbc,d1
	lea	_e(pc),a0
	move.l	4(a4),a1
	jsr	76(a2)
	move.l	#$00003c40,d0
	move.l	#$00002fd0,d1
	lea	_e(pc),a0
	move.l	8(a4),a1
	jsr	76(a2)
	move.l	#$00000074,d0
	move.l	#$00006c1c,d1
	lea	_e(pc),a0
	move.l	12(a4),a1
	jsr	76(a2)
	move.l	#$00002770,d0
	move.l	#$00006ca8,d1
	lea	_e(pc),a0
	move.l	20(a4),a1
	jsr	76(a2)
	move.l	#$00000014,d0
	move.l	#$00009424,d1
	lea	_e(pc),a0
	move.l	24(a4),a1
	jsr	76(a2)
	move.l	#$00000308,d0
	move.l	#$000018a8,d1
	lea	_e(pc),a0
	move.l	d5,a1
	jsr	76(a2)
	move.l	d5,a0
	move.l	0(a4),a1
.rb0:	move.l	(a0)+,d7
	beq.s	.re0
	move.l	(a0)+,d0
	lsl.w	#2,d0
	move.l	(a4,d0.w),d2
.rl0:	move.l	(a0)+,d1
	add.l	d2,(a1,d1.l)
	subq.l	#1,d7
	bne.s	.rl0
	bra.s	.rb0
.re0:
	move.l	rl(pc),a2
	jsr	84(a2)
	lea	hb(pc),a4
	move.l	(a4),a1
	sub.l	a0,a0
	moveq	#1,d0
	jsr	(a1)
	move.l	rl(pc),a2
	pea	0.w
	move.l	(sp)+,-(sp)
	pea	0.w
	jmp	4(a2)
	even
rl:	dc.l	0
hb:	ds.l	32
ws_end:
	end
