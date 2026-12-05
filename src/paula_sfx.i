; src/paula_sfx.i - Ostry stukot dalekopisu / terminala taktycznego (Paula DMA)
AUD0LCH     equ $0a0
AUD0LEN     equ $0a4
AUD0PER     equ $0a6
AUD0VOL     equ $0a8

        section code,code

init_paula_sfx:
        lea     CUSTOM,a5
        move.w  #$000f,DMACON(a5)
        clr.w   AUD0VOL(a5)
        rts

trigger_blip_sfx:
        movem.l a5,-(sp)
        lea     CUSTOM,a5
        move.l  #blip_wave_chip,AUD0LCH(a5)
        move.w  #12,AUD0LEN(a5)         ; 12 slow = 24 bajty ostrego trzasku
        move.w  #135,AUD0PER(a5)        ; krotki, wysoki klik mechaniczny
        move.w  #44,AUD0VOL(a5)         ; wyrazny impuls
        move.w  #$8201,DMACON(a5)
        move.b  #1,blip_timer           ; dokladnie 1 ramka VBL (20 ms)
        movem.l (sp)+,a5
        rts

update_blip_sfx:
        tst.b   blip_timer
        beq.s   .ubs_ok
        subq.b  #1,blip_timer
        bne.s   .ubs_ok
        lea     CUSTOM,a5
        move.w  #$0001,DMACON(a5)
        clr.w   AUD0VOL(a5)
.ubs_ok:
        rts

        even
blip_timer: dc.b 0,0

        section cop_chip,data_c
        even
blip_wave_chip:
        dc.b    127, -128, 110, -95, 80, -60, 45, -30
        dc.b    20, -15, 10, -8, 5, -4, 2, -2
        dc.b    0, 0, 0, 0, 0, 0, 0, 0
        section code,code
