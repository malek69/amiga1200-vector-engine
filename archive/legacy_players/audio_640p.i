; ============================================================================
; audio_640p.i - Bezprzerwaniowe audio Paula DMA (poprawka v2.0.9)
; ============================================================================
AUD0LCH        equ $0a0
AUD0LEN        equ $0a4
AUD0PER        equ $0a6
AUD0VOL        equ $0a8
AUD1LCH        equ $0b0
AUD1LEN        equ $0b4
AUD1PER        equ $0b6
AUD1VOL        equ $0b8
AUDIO_BUF_SIZE equ 8192

setup_paula:
        bset    #1,$bfe201
        bclr    #1,$bfe001              ; wylacz filtr LED
        lea     CUSTOM,a5
        move.l  #pcm_start,pcm_pos
        clr.l   pcm_played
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

        move.w  #AUDIO_PER,AUD0PER(a5)
        move.w  #AUDIO_PER,AUD1PER(a5)
        move.w  #60,AUD0VOL(a5)
        move.w  #60,AUD1VOL(a5)

        move.w  #$8203,DMACON(a5)       ; wlacz AUD0 + AUD1 DMA
        ; Odczekaj 4 linie rastera na pewne zatrzasniecie buf A (fix v2.0.9!)
        moveq   #3,d1
.w_ln:  move.b  $dff006,d0
.w_l2:  cmp.b   $dff006,d0
        beq.s   .w_l2
        dbf     d1,.w_ln

        move.w  #$0180,INTREQ(a5)       ; skasuj poczatkowe IRQ startu
        lea     dma_buf_b,a0
        move.l  a0,AUD0LCH(a5)
        move.l  a0,AUD1LCH(a5)
        rts

poll_paula_dma:
        movem.l d0-d1/a0-a2/a5,-(sp)
        lea     CUSTOM,a5
        move.w  INTREQR(a5),d0
        btst    #7,d0                   ; AUD0 IRQ flag
        beq.s   .no_swap
        move.w  #$0080,INTREQ(a5)

        move.l  pcm_played(pc),d0
        add.l   #AUDIO_BUF_SIZE,d0
        move.l  #pcm_end-pcm_start,d1
        cmp.l   d1,d0
        blo.s   .p_ok
        sub.l   d1,d0
.p_ok:  move.l  d0,pcm_played

        eor.w   #1,pcm_buf_idx
        beq.s   .arm_b
        lea     dma_buf_a,a1
        move.l  a1,AUD0LCH(a5)
        move.l  a1,AUD1LCH(a5)
        bsr.s   fill_pcm_chunk
        bra.s   .no_swap
.arm_b:
        lea     dma_buf_b,a1
        move.l  a1,AUD0LCH(a5)
        move.l  a1,AUD1LCH(a5)
        bsr.s   fill_pcm_chunk
.no_swap:
        movem.l (sp)+,d0-d1/a0-a2/a5
        rts

fill_pcm_chunk:
        move.l  pcm_pos(pc),a0
        lea     pcm_end,a2
        move.w  #AUDIO_BUF_SIZE-1,d0
.cp:    cmp.l   a2,a0
        blo.s   .ok
        lea     pcm_start,a0
.ok:    move.b  (a0)+,(a1)+
        dbf     d0,.cp
        move.l  a0,pcm_pos
        rts
