move.l #bpl_buf_b,draw_bpl1
move.l #bpl_buf_b+10240,draw_bpl2
bsr.w swap_buffers
bsr.w poll_paula_dma
move.l #copper_list,COP1LC(a5)
move.w d0,COPJMP1(a5)
move.w #$83d0,DMACON(a5)
move.l vbr_base(pc),a0
move.l #vbl_irq_handler,$6c(a0)
move.w #$c020,INTENA(a5)
movem.l (sp)+,d0-d7/a0-a6
moveq #1,d0
rts
.get_vbr:
moveq #0,d0
rts
sys_restore:
lea CUSTOM,a5
move.w #$7fff,INTENA(a5)
move.w #$7fff,DMACON(a5)
move.l 4.w,a6
jsr -138(a6)
rts
wait_vbl:
bsr.w wait_blitter
move.b #1,swap_ready
.wv: tst.b swap_ready
bne.s .wv
rts
