CUSTOM equ $dff000
INTREQR equ $01e
DMACON equ $096
INTENA equ $09a
INTREQ equ $09c
AUD0LCH equ $0a0
AUD0LEN equ $0a4
AUD0PER equ $0a6
AUD0VOL equ $0a8
AUD1LCH equ $0b0
AUD1LEN equ $0b4
AUD1PER equ $0b6
AUD1VOL equ $0b8
AUDIO_BUF_SIZE equ 8192

setup_paula:
    bset    #1,$bfe201
    bclr    #1,$bfe001
    lea     CUSTOM,a5
    move.l  #pcm_start,pcm_pos
    move.l  #0,pcm_played
    clr.w   pcm_buf_idx

    lea     dma_buf_a,a1
    bsr.w   fill_pcm_chunk
    lea     dma_buf_b,a1
    bsr.w   fill_pcm_chunk

    move.w  #$0780,INTENA(a5)
    move.w  #$0780,INTREQ(a5)
    move.w  #$000f,DMACON(a5)

    lea     dma_buf_a,a0
    move.l  a0,AUD0LCH(a5)
    move.l  a0,AUD1LCH(a5)
    move.w  #AUDIO_BUF_SIZE/2,AUD0LEN(a5)
    move.w  #AUDIO_BUF_SIZE/2,AUD1LEN(a5)

    move.w  #443,AUD0PER(a5)
    move.w  #443,AUD1PER(a5)
    move.w  #54,AUD0VOL(a5)
    move.w  #54,AUD1VOL(a5)

    move.w  #$8203,DMACON(a5)
    moveq   #31,d0
.w_dma:
    nop
    dbf     d0,.w_dma
    move.w  #$0180,INTREQ(a5)       ; skasuj poczatkowe IRQ startu bufora A!
    lea     dma_buf_b,a0
    move.l  a0,AUD0LCH(a5)
    move.l  a0,AUD1LCH(a5)
    rts

poll_paula_dma:
    lea     CUSTOM,a5
    move.w  INTREQR(a5),d0
    btst    #7,d0
    beq.s   .no_swap
    move.w  #$0080,INTREQ(a5)

    move.l  pcm_played(pc),d0
    add.l   #AUDIO_BUF_SIZE,d0
    move.l  #pcm_end-pcm_start,d1
    cmp.l   d1,d0
    blo.s   .p_ok
    sub.l   d1,d0
.p_ok:
    move.l  d0,pcm_played

    eor.w   #1,pcm_buf_idx
    beq.s   .arm_b
    lea     dma_buf_a,a1
    move.l  a1,AUD0LCH(a5)
    move.l  a1,AUD1LCH(a5)
    bra.w   fill_pcm_chunk
.arm_b:
    lea     dma_buf_b,a1
    move.l  a1,AUD0LCH(a5)
    move.l  a1,AUD1LCH(a5)
    bra.w   fill_pcm_chunk
.no_swap:
    rts

fill_pcm_chunk:
    move.l  pcm_pos(pc),a0
    lea     pcm_end,a2
    move.w  #AUDIO_BUF_SIZE-1,d0
.cp:
    cmp.l   a2,a0
    blo.s   .ok
    lea     pcm_start,a0
.ok:
    move.b  (a0)+,(a1)+
    dbf     d0,.cp
    move.l  a0,pcm_pos
    rts

aud0_irq_handler:
    rte
