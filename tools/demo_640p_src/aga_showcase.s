; ============================================================================
; aga_showcase.s - PRAWDZIWE AGA 640x480 @ 50 FPS:
;   1. BITPLANY (2 bpl, 640x480 PAL HIRES LACE + LOF) -> ostra siatka / ramka
;   2. COPPER   (gradient COLOR0 co 4 linie!) -> zywe niebo & horyzont (0% CPU)
;   3. SPRITY   (SPR0/SPR1 sprzetowe) -> latajace slonce / orb (0% bitplanow!)
; Ustawienia THEA1200 zgodne z Astral Frontier: BEAMCON0=$0020, FMODE=$0003.
; Wyjscie: ESC / LMB.
; ============================================================================

        machine 68020
        section code,code

BPL_SZ      equ 38400                   ; 80 B * 480 linii
SPR_H       equ 32                      ; wysokosc sprita (w liniach niskiej rozdz. -> 64 w lace!)
SPR_VSTART  equ $70
SPR_HSTART  equ $80

start:
        move.l  4.w,a6
        lea     gfx_name(pc),a1
        moveq   #0,d0
        jsr     -552(a6)
        move.l  d0,gfx_base
        beq.w   exit_only
        move.l  d0,a6
        move.l  34(a6),old_view
        sub.l   a1,a1
        jsr     -222(a6)
        jsr     -270(a6)
        jsr     -270(a6)

        bsr.w   build_bitplanes         ; narysuj ostra siatke i ramke na bpl1/bpl2
        bsr.w   build_copper_grad       ; zbuduj dynamiczny gradient Coppera w CHIP RAM
        bsr.w   build_sprite_ptrs       ; ustaw SPR0 -> sprite_sun, SPR1..7 -> pusty

        lea     $dff000,a5
        move.w  #$0020,$1dc(a5)         ; BEAMCON0 = standard PAL
        move.l  #cop_main,$80(a5)
        clr.w   $88(a5)
        move.w  #$83e0,$96(a5)          ; DMA: MASTER+BPL+COP+SPRITE!

        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_node(pc),a1
        jsr     -168(a6)

.loop:
        ; Czekaj na nowa klatke VBL (50 Hz)
        move.l  vbl_cnt(pc),d0
.w:     cmp.l   vbl_cnt(pc),d0
        beq.s   .w

        ; Przesun sprzetowego sprita (SPR0) po krzywej Lissajous — 0% mazania po bitplanach!
        move.l  vbl_cnt(pc),d0
        move.l  d0,d1
        and.w   #255,d1
        lea     sin_tab(pc),a0
        move.b  (a0,d1.w),d2            ; sin (-63..+63)
        ext.w   d2
        add.w   #288,d2                 ; HSTART ($120 = srodek ekranu!)

        move.l  vbl_cnt(pc),d1
        lsl.w   #1,d1
        add.w   #64,d1
        and.w   #255,d1
        move.b  (a0,d1.w),d3            ; cos (-63..+63)
        ext.w   d3
        asr.w   #1,d3
        add.w   #104,d3                 ; Y (73..135)

        bsr.s   update_sprite0_pos

        ; Wyjscie: ESC lub LMB
        move.b  $bfec01,d0
        not.b   d0
        ror.b   #1,d0
        cmp.b   #$45,d0
        beq.s   .done
        btst    #6,$bfe001
        beq.s   .done
        bra.s   .loop

.done:
        move.l  4.w,a6
        moveq   #5,d0
        lea     vbl_node(pc),a1
        jsr     -174(a6)
        move.l  gfx_base(pc),a6
        move.l  38(a6),$dff080
        clr.w   $dff088
        move.l  old_view(pc),a1
        jsr     -222(a6)
        jsr     -270(a6)
        move.l  gfx_base(pc),a1
        move.l  4.w,a6
        jsr     -414(a6)
exit_only:
        moveq   #0,d0
        rts

; Aktualizuje slowa kontrolne SPR0POS / SPR0CTL (d2=X, d3=Y)
update_sprite0_pos:
        lea     spr0_data,a0
        move.w  d3,d0                   ; VSTART (linie low-res)
        move.w  d3,d1
        add.w   #SPR_H,d1               ; VSTOP
        move.w  d2,d4                   ; HSTART (9 bitow!)
        move.w  d0,d5
        lsl.w   #8,d5                   ; VSTART low 8 -> bit 15..8
        lsr.w   #1,d4                   ; HSTART high 8 -> bit 7..0
        or.w    d4,d5
        move.w  d5,(a0)                 ; SPR0POS
        move.w  d1,d5
        lsl.w   #8,d5                   ; VSTOP low 8 -> bit 15..8
        btst    #8,d0
        beq.s   .n1
        bset    #2,d5                   ; VSTART bit 8
.n1:    btst    #8,d1
        beq.s   .n2
        bset    #1,d5                   ; VSTOP bit 8
.n2:    btst    #0,d2
        beq.s   .n3
        bset    #0,d5                   ; HSTART bit 0
.n3:    move.w  d5,2(a0)                ; SPR0CTL
        rts

build_sprite_ptrs:
        lea     cop_spr_ptrs,a0
        move.l  #spr0_data,d0
        move.w  d0,6(a0)
        swap    d0
        move.w  d0,2(a0)
        addq.l  #8,a0
        ; SPR1..SPR7 -> pusty sprite (zero smieci!)
        moveq   #6,d7
.sp:    move.l  #spr_empty,d0
        move.w  d0,6(a0)
        swap    d0
        move.w  d0,2(a0)
        addq.l  #8,a0
        dbf     d7,.sp
        rts

; Buduje 60 pasow gradientu Coppera na COLOR0 ($0180) od linii $2C do $11C!
build_copper_grad:
        lea     cop_grad,a0
        lea     grad_pal(pc),a1
        move.w  #$2c,d0                 ; linia startowa PAL
        moveq   #59,d7
.gl:
        cmp.w   #$100,d0
        blo.s   .no_wrap
        tst.b   did_wrap
        bne.s   .no_wrap
        move.l  #$ffdffffe,(a0)+        ; przekroczenie linii 255!
        move.b  #1,did_wrap
.no_wrap:
        move.w  d0,d1
        and.w   #$00ff,d1
        lsl.w   #8,d1
        or.w    #$0007,d1               ; WAIT (d1, $07)
        move.w  d1,(a0)+
        move.w  #$fffe,(a0)+
        move.w  #$0180,(a0)+            ; COLOR00
        move.w  (a1)+,(a0)+             ; RGB12 koloru nieba/horyzontu!
        addq.w  #4,d0
        dbf     d7,.gl
        move.l  #$fffffffe,(a0)+        ; koniec Copper listy
        rts

; Rysuje ostra geometrie na bpl1 (ramka + horyzont + promienie perspektywy!)
build_bitplanes:
        lea     bpl1,a0
        lea     bpl2,a1
        move.l  #9599,d0
        moveq   #0,d1
.cl:    move.l  d1,(a0)+
        move.l  d1,(a1)+
        dbf     d0,.cl

        ; Pozioma linia ramki u gory i u dolu (bpl1)
        lea     bpl1+(20*80),a0
        lea     bpl1+(458*80),a1
        moveq   #19,d0
        moveq   #-1,d1
.rb:    move.l  d1,(a0)+
        move.l  d1,(a1)+
        dbf     d0,.rb

        ; Pionowa ramka po lewej i prawej (bpl1)
        lea     bpl1+(20*80),a0
        move.w  #439,d0
.vb:    or.b    #$c0,(a0)
        or.b    #$03,79(a0)
        lea     80(a0),a0
        dbf     d0,.vb

        ; Podloga perspektywiczna: poziome pasy co coraz wiekszy krok (bpl2, y=260..450)
        lea     bpl2+(260*80),a0
        moveq   #19,d0
        moveq   #-1,d1
.hz:    move.l  d1,(a0)+                ; linia horyzontu
        move.l  d1,(a0)+
        ; powtorz jeszcze 18 longow -> caly wiersz
        moveq   #17,d2
.hz2:   move.l  d1,(a0)+
        dbf     d2,.hz2
        lea     bpl2+(280*80),a0
        bsr.s   .hline
        lea     bpl2+(308*80),a0
        bsr.s   .hline
        lea     bpl2+(346*80),a0
        bsr.s   .hline
        lea     bpl2+(396*80),a0
        bsr.s   .hline
        ; Pionowe linie siatki na dole (co 64 px)
        lea     bpl2+(260*80),a0
        move.w  #198,d0
.vg:    or.b    #$80,8(a0)
        or.b    #$80,16(a0)
        or.b    #$80,24(a0)
        or.b    #$80,32(a0)
        or.b    #$80,40(a0)
        or.b    #$80,48(a0)
        or.b    #$80,56(a0)
        or.b    #$80,64(a0)
        or.b    #$80,72(a0)
        lea     80(a0),a0
        dbf     d0,.vg
        rts
.hline: moveq   #19,d2
        moveq   #-1,d3
.hl:    move.l  d3,(a0)+
        dbf     d2,.hl
        rts

vbl_server:
        lea     $dff000,a0
        move.w  4(a0),d0                ; VPOSR
        btst    #15,d0
        bne.s   .shf
        move.w  #$8000,$2a(a0)          ; LOF
        move.l  #bpl1+80,d0
        move.l  #bpl2+80,d1
        bra.s   .set
.shf:   move.w  #$0000,$2a(a0)
        move.l  #bpl1,d0
        move.l  #bpl2,d1
.set:   lea     cop_bpls,a1
        move.w  d0,6(a1)
        swap    d0
        move.w  d0,2(a1)
        move.w  d1,14(a1)
        swap    d1
        move.w  d1,10(a1)
        addq.l  #1,vbl_cnt
        moveq   #0,d0
        rts

        cnop    0,4
gfx_base:  dc.l 0
old_view:  dc.l 0
vbl_cnt:   dc.l 0
did_wrap:  dc.b 0
        cnop    0,4
vbl_node:
        dc.l    0,0
        dc.b    2,0
        dc.l    vbl_name
        dc.l    0
        dc.l    vbl_server
gfx_name:  dc.b "graphics.library",0
vbl_name:  dc.b "AGA_Showcase_VBL",0

; 60-krokowy gradient RGB12: nocny granat -> fiolet -> magenta -> pomarancz -> ciemne morze!
grad_pal:
        dc.w $001,$001,$002,$002,$012,$013,$013,$113,$114,$214
        dc.w $215,$315,$415,$515,$615,$715,$815,$925,$a24,$b34
        dc.w $c43,$d52,$e62,$f71,$f82,$fa3,$fc5,$fe7,$fff,$fa4
        dc.w $614,$413,$303,$203,$102,$102,$002,$002,$001,$001
        dc.w $001,$001,$001,$002,$002,$012,$012,$012,$013,$013
        dc.w $013,$013,$002,$002,$002,$001,$001,$001,$001,$001

; 256-bajtowa tabela sin (-63..+63)
sin_tab:
        dc.b 0,2,3,5,6,8,9,11,12,14,15,17,18,20,21,23
        dc.b 24,25,27,28,30,31,32,34,35,36,37,38,40,41,42,43
        dc.b 44,45,46,47,48,49,50,51,52,52,53,54,55,55,56,57
        dc.b 57,58,58,59,59,60,60,61,61,61,62,62,62,62,62,62
        dc.b 63,62,62,62,62,62,62,61,61,61,60,60,59,59,58,58
        dc.b 57,57,56,55,55,54,53,52,52,51,50,49,48,47,46,45
        dc.b 44,43,42,41,40,38,37,36,35,34,32,31,30,28,27,25
        dc.b 24,23,21,20,18,17,15,14,12,11,9,8,6,5,3,2
        dc.b 0,-2,-3,-5,-6,-8,-9,-11,-12,-14,-15,-17,-18,-20,-21,-23
        dc.b -24,-25,-27,-28,-30,-31,-32,-34,-35,-36,-37,-38,-40,-41,-42,-43
        dc.b -44,-45,-46,-47,-48,-49,-50,-51,-52,-52,-53,-54,-55,-55,-56,-57
        dc.b -57,-58,-58,-59,-59,-60,-60,-61,-61,-61,-62,-62,-62,-62,-62,-62
        dc.b -63,-62,-62,-62,-62,-62,-62,-61,-61,-61,-60,-60,-59,-59,-58,-58
        dc.b -57,-57,-56,-55,-55,-54,-53,-52,-52,-51,-50,-49,-48,-47,-46,-45
        dc.b -44,-43,-42,-41,-40,-38,-37,-36,-35,-34,-32,-31,-30,-28,-27,-25
        dc.b -24,-23,-21,-20,-18,-17,-15,-14,-12,-11,-9,-8,-6,-5,-3,-2

        section chip_cop,data_c
        cnop    0,8
cop_main:
        dc.w    $0100,$a205             ; 2 bpl, HIRES, LACE, PAL
        dc.w    $0102,$0000
        dc.w    $0104,$0000             ; BPLCON2: sprity SPR0..7 NAD bitplanami!
        dc.w    $0106,$0000
        dc.w    $01fc,$0003             ; FMODE = 4x fetch AGA
        dc.w    $008e,$2c81
        dc.w    $0090,$1cc1
        dc.w    $0092,$0038
        dc.w    $0094,$00c0
        dc.w    $0108,$0050
        dc.w    $010a,$0050
        ; Paleta bitplanow (1..3)
        dc.w    $0182,$08ff             ; bpl1: cyjan (ramka)
        dc.w    $0184,$0f48             ; bpl2: neon rozowy (siatka)
        dc.w    $0186,$0ff8             ; przeciecie: zloto
        ; Paleta sprita SPR0 (rejestry COLOR17..19!)
        dc.w    $01a2,$0ff0             ; kolor 1: jasne zloto
        dc.w    $01a4,$0f60             ; kolor 2: pomarancz
        dc.w    $01a6,$0fff             ; kolor 3: bialy blask
cop_bpls:
        dc.w    $00e0,0,$00e2,0
        dc.w    $00e4,0,$00e6,0
cop_spr_ptrs:
        dc.w    $0120,0,$0122,0
        dc.w    $0124,0,$0126,0
        dc.w    $0128,0,$012a,0
        dc.w    $012c,0,$012e,0
        dc.w    $0130,0,$0132,0
        dc.w    $0134,0,$0136,0
        dc.w    $0138,0,$013a,0
        dc.w    $013c,0,$013e,0
cop_grad:
        ds.l    128                     ; miejsce na 60 pasow WAIT + MOVE COLOR0

        ; Sprite SPR0: swiecaca kula 16x32 (3 kolory + przezroczystosc = 0% mazania!)
        cnop    0,8
spr0_data:
        dc.w    $7080,$9000             ; SPR0POS / SPR0CTL (aktualizowane w locie!)
        dc.w    $0000,$03c0
        dc.w    $0000,$0ff0
        dc.w    $03c0,$1c38
        dc.w    $0ff0,$381c
        dc.w    $1ff8,$6006
        dc.w    $3ffc,$4002
        dc.w    $3ffc,$c003
        dc.w    $7ffe,$8001
        dc.w    $7ffe,$8f01
        dc.w    $ffff,$1f80
        dc.w    $ffff,$3fc0
        dc.w    $ffff,$3fc0
        dc.w    $ffff,$1f80
        dc.w    $7ffe,$8f01
        dc.w    $7ffe,$8001
        dc.w    $3ffc,$c003
        dc.w    $3ffc,$4002
        dc.w    $1ff8,$6006
        dc.w    $0ff0,$381c
        dc.w    $03c0,$1c38
        dc.w    $0000,$0ff0
        dc.w    $0000,$03c0
        ds.w    20,0
        dc.w    $0000,$0000             ; terminator sprita

spr_empty:
        dc.w    $0000,$0000

        section chip_bpl,bss_c
        cnop    0,8
bpl1:   ds.b    BPL_SZ
bpl2:   ds.b    BPL_SZ
        end
