	include	"whdload.i"
	machine	68020
	section	code,code
ws:	SLAVE_HEADER
	dc.w	17
	dc.w	WHDLF_NoError|WHDLF_Req68020|WHDLF_ReqAGA|WHDLF_ClearMem
	dc.l	$00200000
	dc.l	0
	dc.w	_start-ws
	dc.w	0
	dc.w	0
	dc.b	0
	dc.b	$59
ws_exp:	dc.l	$00780000
	dc.w	_n-ws,_c-ws,_i-ws
	dc.w	0
	dc.l	0
	dc.w	0,0
_n:	dc.b	"Vector Engine 3D AGA v2.0.3",0
_c:	dc.b	"malek69 & Gemini AI (2026)",0
_i:	dc.b	"AGA 640x480 Non-Interlaced | Clean Paula DMA Audio",10,"THEA1200 / Amiga 1200 WHDLoad Release",10,"Press Fire / LMB / ESC to Exit",0
_e:	dc.b	"VECTOR_ENGINE",0
	even
_start:	lea	rl(pc),a1
	move.l	a0,(a1)
	move.l	a0,a2
	lea	$1000.w,a6
	move.l	a6,4.w
	move.w	#$0003,296(a6)
	move.w	#$4ef9,-30(a6)
	lea	s_sup(pc),a0
	move.l	a0,-28(a6)
	move.w	#$4ef9,-132(a6)
	lea	s_rts(pc),a0
	move.l	a0,-130(a6)
	move.w	#$4ef9,-138(a6)
	move.l	a0,-136(a6)
	move.w	#$4ef9,-414(a6)
	move.l	a0,-412(a6)
	move.w	#$4ef9,-552(a6)
	lea	s_opn(pc),a0
	move.l	a0,-550(a6)
	lea	$1400.w,a3
	lea	s_cop(pc),a0
	move.l	a0,38(a3)
	move.w	#$4ef9,-222(a3)
	lea	s_rts(pc),a0
	move.l	a0,-220(a3)
	move.w	#$4ef9,-456(a3)
	move.l	a0,-454(a3)
	move.w	#$4ef9,-462(a3)
	move.l	a0,-460(a3)
	move.w	#$4ef9,-270(a3)
	lea	s_tof(pc),a0
	move.l	a0,-268(a3)
	move.l	ws_exp(pc),a3
	lea	_e(pc),a0
	move.l	a3,a1
	jsr	(resload_LoadFile,a2)
	move.l	a3,a0
	clr.l	-(a7)
	move.l	#$00040000,-(a7)
	pea	WHDLTAG_CHIPPTR
	pea	8.w
	pea	WHDLTAG_ALIGN
	move.l	a7,a1
	jsr	(resload_Relocate,a2)
	add.w	#20,a7
	jsr	(a3)
	pea	TDREASON_OK.w
	move.l	rl(pc),a0
	jmp	(resload_Abort,a0)
s_opn:	move.l	#$1400,d0
s_rts:	rts
s_sup:	moveq	#0,d0
	rts
s_tof:	move.l	$dff004,d0
	and.l	#$1ff00,d0
	cmp.l	#$12000,d0
	bne.s	s_tof
	rts
s_cop:	dc.l	$01000200,$fffffffe
rl:	dc.l	0
	end
