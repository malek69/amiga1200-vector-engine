; src/starfield3d.i - Szybkie pole gwiazd 3D w tle (64 gwiazdy, zero narzutu C2P)
STAR_CNT    equ 64
        section code,code

init_starfield:
        lea     star_clear_ptrs,a0
        moveq   #STAR_CNT-1,d0
.ic:    clr.l   (a0)+
        dbf     d0,.ic
        rts

clear_stars_3d:
        lea     star_clear_ptrs,a0
        moveq   #STAR_CNT-1,d0
        moveq   #0,d1
.cl:    move.l  (a0)+,d2
        beq.s   .nx
        move.l  d2,a1
        move.b  d1,(a1)
.nx:    dbf     d0,.cl
        rts

; Wejscie: d4.w = predkosc lotu (np. 4)
update_draw_stars_3d:
        movem.l d0-d7/a0-a3,-(sp)
        lea     stars_data(pc),a0
        lea     star_clear_ptrs,a1
        lea     recip_table_32,a2
        lea     chunky_buf,a3
        moveq   #STAR_CNT-1,d7

.st_lp: move.w  (a0),d0                 ; sx
        move.w  2(a0),d1                ; sy
        move.w  4(a0),d2                ; sz
        sub.w   d4,d2                   ; zblizaj do kamery
        cmp.w   #32,d2
        bgt.s   .z_ok
        add.w   #460,d2                 ; resetuj gwiazde w glebi
.z_ok:  move.w  d2,4(a0)
        addq.l  #6,a0

        move.l  (a2,d2.w*4),d3          ; inv_z
        ext.l   d0
        muls.l  d3,d0
        asr.l   #8,d0
        add.w   #160,d0                 ; px
        cmp.w   #319,d0
        bhi.s   .st_off

        ext.l   d1
        muls.l  d3,d1
        asr.l   #8,d1
        asr.l   #1,d1
        neg.w   d1
        add.w   #64,d1                 ; py
        cmp.w   #127,d1
        bhi.s   .st_off

        ; Jasnosc gwiazdy (95 = najjasniejsza blisko, 84 = przygaszona daleko)
        moveq   #95,d5
        lsr.w   #5,d2
        sub.w   d2,d5
        cmp.w   #83,d5
        bge.s   .c_ok
        moveq   #83,d5
.c_ok:
        mulu.w  #320,d1
        add.w   d0,d1
        lea     (a3,d1.l),a4
        move.b  d5,(a4)
        move.l  a4,(a1)+
        dbf     d7,.st_lp
        bra.s   .st_end
.st_off:
        clr.l   (a1)+
        dbf     d7,.st_lp
.st_end:
        movem.l (sp)+,d0-d7/a0-a3
        rts

        even
stars_data:
        dc.w   114,   92,  339
        dc.w   -91,  196,  462
        dc.w    80,   -4,  365
        dc.w   108,  -43,  240
        dc.w   -51,  189,  376
        dc.w   113, -145,  257
        dc.w   148, -167,  298
        dc.w    96,    6,  246
        dc.w    58,  139,   49
        dc.w   101,  104,  100
        dc.w   211,  -74,  127
        dc.w    61,  147,  393
        dc.w   208,  108,  175
        dc.w   -55,   80,   74
        dc.w  -216, -164,  248
        dc.w  -205,  145,   48
        dc.w   -59, -100,   93
        dc.w    31, -100,  271
        dc.w    61, -194,  447
        dc.w    81,   21,  332
        dc.w   -26,   81,   63
        dc.w    54,  -91,  353
        dc.w   -75,   70,  309
        dc.w   -71,  196,  379
        dc.w  -209,  182,  293
        dc.w   206, -188,  452
        dc.w   239,   77,  425
        dc.w   101,  176,  325
        dc.w     3,  -66,   74
        dc.w  -127, -170,  127
        dc.w    63, -160,  138
        dc.w   190,   76,  466
        dc.w    -1, -173,  323
        dc.w  -107,   18,  218
        dc.w  -217,   20,  187
        dc.w  -101, -172,  364
        dc.w   212,  -23,  234
        dc.w  -190,  -94,  220
        dc.w     9,  167,  149
        dc.w   -64, -131,  287
        dc.w   141,  113,  259
        dc.w    -2, -119,  153
        dc.w    81,    1,  359
        dc.w   -61,  190,  359
        dc.w   167, -119,  407
        dc.w   220,  118,  397
        dc.w    69, -180,   55
        dc.w   -64,  128,  263
        dc.w    54,  190,  319
        dc.w    62,  199,  246
        dc.w   107,  -85,  196
        dc.w   190,   97,  234
        dc.w   129, -127,  359
        dc.w    22,  190,  422
        dc.w   -18,   -3,  456
        dc.w  -173,   35,  395
        dc.w  -258,  -25,   83
        dc.w    21,   51,  309
        dc.w   138, -129,   59
        dc.w   256,   97,  233
        dc.w   -60,  127,  267
        dc.w  -144,  141,  164
        dc.w    48, -174,  291
        dc.w   -43,  -18,  313

        section vec_fast,bss_p
        even
star_clear_ptrs: ds.l STAR_CNT
        section code,code
