#!/usr/bin/env python3
"""
build_scenowy_hdf.py - Buduje pelny dysk scenowy VectorDemos_SCENOWY_THEA1200.hdf
z 8 demami (6x STREAM_PLAY 28.15 kHz + Fluke 1 + Fluke 2) oraz nowa wybieralka
DEMO_MENU v2.0 z PODGLADEM GRAFICZNYM (192x120 16 kol.) i panelem INFO/CREDITS.
"""
import math, os, shutil, subprocess, sys, tempfile
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "tools", "demo_640p_src")
OUT_DIR = os.path.join(REPO, "releases", "v2.0.9_super_hdf")
STAGE = os.path.join(OUT_DIR, "_stage")

# Wspolna paleta 16 kolorow dla menu (0..15): ciemny UI + bogate kolory do podgladow!
PAL16 = [
    (6, 10, 24),      # 0: tlo (ciemny granat)
    (15, 26, 56),     # 1: panel naglowka
    (28, 52, 104),    # 2: podswietlenie wyboru
    (44, 64, 110),    # 3: sredni niebieski
    (56, 212, 255),   # 4: jasny cyjan (ramka)
    (255, 72, 136),   # 5: magenta / roz
    (255, 216, 72),   # 6: zloty (aktywny wybor)
    (244, 248, 255),  # 7: bialy
    (156, 176, 208),  # 8: jasnoszary
    (64, 208, 112),   # 9: zielony / szmaragd
    (240, 112, 48),   # 10: pomaranczowy / czerwien
    (96, 128, 255),   # 11: kobalt / indygo
    (176, 96, 255),   # 12: fiolet
    (80, 90, 110),    # 13: ciemnoszary
    (16, 20, 32),     # 14: prawie czarny (cienie podgladow)
    (255, 255, 255),  # 15: czysta biel
]

THUMB_W, THUMB_H = 192, 120

DEMOS = [
    # (label, info1, info2, info3, run_cmd, img_src, img_sec)
    ("1. BAD APPLE!!",       "ZUN / ANIRA (TOUHOU)", "640x480@50  3:39", "UNI: V64L 2-COL", "UNI_PLAY DH0:badapple",  os.path.join(REPO, "demos/badapple/badapple.mp4"),   42),
    ("2. MEDIAN",            "HAUJOBB (1998)",       "640x480@50  2:10", "UNI: V64Q 4-COL", "UNI_PLAY DH0:median",    os.path.join(REPO, "demos/median/hi.mp4"),          102),
    ("3. INTRINSIC GRAVITY", "STILL (2014)",         "640x480@50  3:35", "UNI: V64Q VIVID", "UNI_PLAY DH0:intrinsic", os.path.join(REPO, "demos/intrinsic/intrinsic.mp4"), 170),
    ("4. HERO (BLENDER)",    "BLENDER STUDIO (CC)",  "320x200@25  2:28", "UNI: R32L 32COL", "UNI_PLAY DH0:hero",      os.path.join(REPO, "demos/hero/hero_cut.mp4"),        51),
]

def grab_thumb_4bit(path, sec):
    """Pobiera klatke i kwantuje do 192x120 z uzyciem PAL16, pakujac po 2 px na bajt (11520 B)."""
    pal_arr = np.array(PAL16, dtype=np.float32)
    bgr = None
    if os.path.exists(path):
        if sec is None:
            bgr = cv2.imread(path)
        else:
            cap = cv2.VideoCapture(path)
            cap.set(cv2.CAP_PROP_POS_MSEC, sec * 1000.0)
            ok, frame = cap.read()
            cap.release()
            if ok:
                bgr = frame
    if bgr is None:
        rgb = np.zeros((THUMB_H, THUMB_W, 3), dtype=np.uint8)
        rgb[:, :] = (16, 28, 56)
    else:
        h, w = bgr.shape[:2]
        # Dopasuj z zachowaniem proporcji (cover crop)
        scale = max(THUMB_W / w, THUMB_H / h)
        nw, nh = int(round(w * scale)), int(round(h * scale))
        rs = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)
        x0 = (nw - THUMB_W) // 2
        y0 = (nh - THUMB_H) // 2
        crop = rs[y0:y0+THUMB_H, x0:x0+THUMB_W]
        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)

    # Kwantyzacja najblizszy sasiad w PAL16
    px = rgb.astype(np.float32).reshape(-1, 3)
    dists = np.sum((px[:, None, :] - pal_arr[None, :, :]) ** 2, axis=2)
    idx = np.argmin(dists, axis=1).astype(np.uint8).reshape(THUMB_H, THUMB_W)
    # Spakuj po 2 piksele na bajt (gorny nibble = lewy px, dolny = prawy px)
    packed = ((idx[:, 0::2] << 4) | idx[:, 1::2]).tobytes()
    assert len(packed) == (THUMB_W * THUMB_H) // 2
    return packed

def gen_font_8x8_asm():
    """Odczytuje prawdziwa, ostra czcionke bitmapowa 8x8 (cp850-8x8.psfu.gz) - zero rozmycia TTF!"""
    import gzip, struct
    psf_path = "/usr/share/kbd/consolefonts/cp850-8x8.psfu.gz"
    data = gzip.open(psf_path, "rb").read()
    # PSF2 magic = \x72\xb5\x4a\x86, PSF1 magic = \x36\x04
    if data[:4] == b"\x72\xb5\x4a\x86":
        _, version, hdr_sz, flags, num_glyphs, bytes_per_glyph, height, width = struct.unpack("<IIIIIIII", data[:32])
        glyphs = data[hdr_sz:]
    else:
        _, mode, bytes_per_glyph = struct.unpack("<HBB", data[:4])
        glyphs = data[4:]
    lines = ["font_8x8:"]
    for code in range(32, 96):
        off = code * bytes_per_glyph
        rows = [f"${glyphs[off + y]:02x}" for y in range(8)]
        lines.append(f"        dc.b {','.join(rows)}")
    return "\n".join(lines) + "\n"

def build_menu_v2():
    print("[1] Generowanie miniaturek 192x120 (16 kol.) i DEMO_MENU v2.0...", flush=True)
    with tempfile.TemporaryDirectory() as td:
        thumb_bins = []
        for i, d in enumerate(DEMOS):
            raw = grab_thumb_4bit(d[5], d[6])
            fn = f"thumb_{i}.raw"
            open(os.path.join(td, fn), "wb").write(raw)
            thumb_bins.append(fn)

        pal_asm = "\n".join(f"        dc.l ${(r<<16)|(g<<8)|b:06x}" for r, g, b in PAL16)
        lbl_lines = []
        inf_lines = []
        cmd_lines = []
        for i, d in enumerate(DEMOS):
            lbl_lines.append(f'lbl_{i}: dc.b "{d[0]}",0')
            inf_lines.append(f'i1_{i}: dc.b "{d[1]}",0')
            inf_lines.append(f'i2_{i}: dc.b "{d[2]}",0')
            inf_lines.append(f'i3_{i}: dc.b "{d[3]}",0')
            cmd_lines.append(f'cmd_{i}: dc.b "{d[4]}",10,0')
        lbl_lines.append('lbl_4: dc.b "5. EXIT TO AMIGADOS",0')

        thumb_inc = "\n".join(f'th_{i}: incbin "{fn}"' for i, fn in enumerate(thumb_bins))
        asm = f"""
        machine 68020
        section code,code

NUM_ITEMS equ 5
THUMB_W   equ 192
THUMB_H   equ 120
THUMB_X   equ 416
THUMB_Y   equ 116

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   fail_ret

        lea     menu_pal16,a0
        bsr.w   load_fluke_pal16
        clr.w   sel_idx
        clr.w   prev_joy_y
        clr.b   prev_key
        move.b  #1,need_redraw
        bsr.w   wait_vbl
        moveq   #10,d7
.deb:   bsr.w   wait_vbl
        dbf     d7,.deb

menu_loop:
        tst.b   need_redraw
        beq.s   .no_rd
        clr.b   need_redraw
        bsr.w   draw_menu
        move.b  #1,swap_ready
.no_rd:
        bsr.w   wait_vbl

        ; 1. Klawiatura
        move.b  $bfec01,d0
        cmp.b   prev_key(pc),d0
        beq.s   .no_key
        move.b  d0,prev_key
        not.b   d0
        ror.b   #1,d0
        tst.b   d0
        bmi.s   .no_key
        cmp.b   #$4c,d0
        beq.w   move_up
        cmp.b   #$4d,d0
        beq.w   move_dn
        cmp.b   #$44,d0
        beq.w   confirm
        cmp.b   #$40,d0
        beq.w   confirm
        cmp.b   #$45,d0
        beq.w   exit_dos
        cmp.b   #$01,d0
        blo.s   .no_key
        cmp.b   #$09,d0
        bhi.s   .no_key
        subq.b  #1,d0
        ext.w   d0
        move.w  d0,sel_idx
        bra.w   confirm
.no_key:
        ; 2. Joystick Port 1
        move.w  CUSTOM+$00c,d0
        move.w  d0,d1
        lsr.w   #1,d1
        eor.w   d0,d1
        moveq   #0,d2
        btst    #8,d1
        beq.s   .nj1
        moveq   #-1,d2
.nj1:   btst    #0,d1
        beq.s   .nj2
        moveq   #1,d2
.nj2:   cmp.w   prev_joy_y(pc),d2
        beq.s   .no_jc
        move.w  d2,prev_joy_y
        tst.w   d2
        bmi.w   move_up
        bgt.w   move_dn
.no_jc:
        btst    #7,CIAAPRA
        beq.w   confirm
        btst    #6,CIAAPRA
        beq.w   confirm
        bra.w   menu_loop

move_up:
        move.w  sel_idx(pc),d0
        subq.w  #1,d0
        bpl.s   .ok
        moveq   #NUM_ITEMS-1,d0
.ok:    move.w  d0,sel_idx
        move.b  #1,need_redraw
        bra.w   menu_loop

move_dn:
        move.w  sel_idx(pc),d0
        addq.w  #1,d0
        cmp.w   #NUM_ITEMS,d0
        blo.s   .ok
        moveq   #0,d0
.ok:    move.w  d0,sel_idx
        move.b  #1,need_redraw
        bra.w   menu_loop

confirm:
        move.w  sel_idx(pc),d0
        cmp.w   #NUM_ITEMS-1,d0
        beq.s   exit_dos
        ; Zapamietaj wybrane polecenie, oddaj system i wywolaj bezposrednio
        ; przez dos.library Execute() (wbudowane w ROM Kickstart 3.1 - zero C:Delete!)
        move.w  d0,d4
.wrel:  btst    #7,CIAAPRA
        beq.s   .wrel
        btst    #6,CIAAPRA
        beq.s   .wrel
        bsr.w   sys_restore
        move.w  d4,d0
        bsr.w   exec_demo_cmd
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   fail_ret
        lea     menu_pal16,a0
        bsr.w   load_fluke_pal16
        clr.w   prev_joy_y
        clr.b   prev_key
        move.b  #1,need_redraw
        moveq   #12,d7
.deb2:  bsr.w   wait_vbl
        dbf     d7,.deb2
        bra.w   menu_loop

exit_dos:
        moveq   #0,d0
done_exit:
        move.l  d0,ret_val
.wrel2: btst    #7,CIAAPRA
        beq.s   .wrel2
        btst    #6,CIAAPRA
        beq.s   .wrel2
        bsr.w   sys_restore
        movem.l (sp)+,d0-a6
        move.l  ret_val(pc),d0
        rts
fail_ret:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; d0 = indeks dema 0..7 -> uruchamia cmd_X przez dos.library Execute(cmd, 0, 0)
exec_demo_cmd:
        movem.l d0-d5/a0-a2/a6,-(sp)
        move.w  d0,d4
        move.l  4.w,a6
        lea     dos_name(pc),a1
        moveq   #36,d0
        jsr     -552(a6)                ; OpenLibrary("dos.library", 36)
        tst.l   d0
        beq.s   .ex_dn
        move.l  d0,a6
        lea     cmd_ptrs(pc),a0
        move.l  (a0,d4.w*4),d1
        moveq   #0,d2                   ; input = NULL
        moveq   #0,d3                   ; output = NULL
        jsr     -222(a6)                ; Execute(command, input, output)
        move.l  a6,a1
        move.l  4.w,a6
        jsr     -414(a6)                ; CloseLibrary()
.ex_dn: movem.l (sp)+,d0-d5/a0-a2/a6
        rts

; ----------------------------------------------------------------------------
; draw_menu - Lewy panel z lista (9 poz.) + prawy podglad 192x120 + INFO
; ----------------------------------------------------------------------------
draw_menu:
        movem.l d0-d7/a0-a4,-(sp)
        lea     chunky_buf,a0
        move.w  #(640*480/16)-1,d0
        moveq   #0,d1
.cl:    move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl

        ; Naglowek
        move.w  #16,d0
        move.w  #16,d1
        move.w  #608,d2
        move.w  #74,d3
        moveq   #1,d4
        bsr.w   fill_rect
        move.w  #16,d0
        move.w  #16,d1
        move.w  #608,d2
        move.w  #3,d3
        moveq   #4,d4
        bsr.w   fill_rect
        move.w  #16,d0
        move.w  #87,d1
        move.w  #608,d2
        move.w  #3,d3
        moveq   #4,d4
        bsr.w   fill_rect

        lea     txt_title(pc),a0
        move.w  #32,d0
        move.w  #28,d1
        moveq   #7,d4
        bsr.w   draw_str_2x
        lea     txt_sub(pc),a0
        move.w  #32,d0
        move.w  #62,d1
        moveq   #4,d4
        bsr.w   draw_str_1x

        ; Lista 9 pozycji (lewy panel, x=24, krok Y=32, czcionka 2x16 -> 16px wys)
        moveq   #0,d6
.ilp:   move.w  d6,d1
        mulu.w  #32,d1
        add.w   #116,d1
        cmp.w   sel_idx(pc),d6
        bne.s   .ns
        movem.l d1/d6,-(sp)
        move.w  #16,d0
        subq.w  #6,d1
        move.w  #376,d2
        move.w  #28,d3
        moveq   #2,d4
        bsr.w   fill_rect
        move.w  #16,d0
        move.w  d6,d1
        mulu.w  #32,d1
        add.w   #110,d1
        move.w  #5,d2
        move.w  #28,d3
        moveq   #6,d4
        bsr.w   fill_rect
        movem.l (sp)+,d1/d6
        moveq   #6,d4
        bra.s   .dt
.ns:    moveq   #8,d4
.dt:    lea     lbl_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        move.w  #28,d0
        bsr.w   draw_str_2x
        addq.w  #1,d6
        cmp.w   #NUM_ITEMS,d6
        blo.s   .ilp

        ; Prawy panel: ramka podgladu 192x120 + panel INFO
        move.w  #THUMB_X-4,d0
        move.w  #THUMB_Y-4,d1
        move.w  #THUMB_W+8,d2
        move.w  #THUMB_H+8,d3
        moveq   #4,d4
        bsr.w   fill_rect

        move.w  sel_idx(pc),d6
        cmp.w   #4,d6
        bhs.s   .no_thumb
        lea     thumb_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        bsr.w   draw_thumb_4bit
        bra.s   .do_info
.no_thumb:
        move.w  #THUMB_X,d0
        move.w  #THUMB_Y,d1
        move.w  #THUMB_W,d2
        move.w  #THUMB_H,d3
        moveq   #1,d4
        bsr.w   fill_rect
        lea     txt_dos(pc),a0
        move.w  #THUMB_X+44,d0
        move.w  #THUMB_Y+52,d1
        moveq   #6,d4
        bsr.w   draw_str_1x

.do_info:
        ; Panel INFO pod obrazkiem
        move.w  #THUMB_X-4,d0
        move.w  #THUMB_Y+THUMB_H+14,d1
        move.w  #THUMB_W+8,d2
        move.w  #112,d3
        moveq   #1,d4
        bsr.w   fill_rect
        move.w  #THUMB_X-4,d0
        move.w  #THUMB_Y+THUMB_H+14,d1
        move.w  #THUMB_W+8,d2
        move.w  #2,d3
        moveq   #4,d4
        bsr.w   fill_rect

        move.w  sel_idx(pc),d6
        cmp.w   #4,d6
        bhs.s   .info_done
        lea     i1_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        move.w  #THUMB_X+2,d0
        move.w  #THUMB_Y+THUMB_H+26,d1
        moveq   #6,d4
        bsr.w   draw_str_1x
        lea     i2_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        move.w  #THUMB_X+2,d0
        move.w  #THUMB_Y+THUMB_H+54,d1
        moveq   #7,d4
        bsr.w   draw_str_1x
        lea     i3_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        move.w  #THUMB_X+2,d0
        move.w  #THUMB_Y+THUMB_H+82,d1
        moveq   #9,d4
        bsr.w   draw_str_1x
.info_done:

        ; Stopka
        move.w  #16,d0
        move.w  #426,d1
        move.w  #608,d2
        move.w  #3,d3
        moveq   #4,d4
        bsr.w   fill_rect
        lea     txt_foot(pc),a0
        move.w  #28,d0
        move.w  #444,d1
        moveq   #7,d4
        bsr.w   draw_str_1x

        bsr.w   c2p_640x480_4bpl
        movem.l (sp)+,d0-d7/a0-a4
        rts

; a0 = thumb 4-bit packed (96 bajtow na wiersz x 120 wierszy)
draw_thumb_4bit:
        movem.l d0-d3/a0-a2,-(sp)
        lea     chunky_buf+(THUMB_Y*640)+THUMB_X,a1
        move.w  #THUMB_H-1,d0
.ty:    move.l  a1,a2
        moveq   #(THUMB_W/2)-1,d1
.tx:    moveq   #0,d2
        move.b  (a0)+,d2
        move.b  d2,d3
        lsr.b   #4,d3
        move.b  d3,(a2)+
        and.b   #$0f,d2
        move.b  d2,(a2)+
        dbf     d1,.tx
        lea     640(a1),a1
        dbf     d0,.ty
        movem.l (sp)+,d0-d3/a0-a2
        rts

fill_rect:
        movem.l d0-d5/a0-a1,-(sp)
        lea     chunky_buf,a0
        move.w  d1,d5
        mulu.w  #640,d5
        add.l   d5,a0
        add.w   d0,a0
        subq.w  #1,d3
.fy:    move.l  a0,a1
        move.w  d2,d5
        subq.w  #1,d5
.fx:    move.b  d4,(a1)+
        dbf     d5,.fx
        lea     640(a0),a0
        dbf     d3,.fy
        movem.l (sp)+,d0-d5/a0-a1
        rts

; Czcionka 8x8 -> 16x16
draw_str_2x:
        movem.l d0-d7/a0-a3,-(sp)
.ch:    moveq   #0,d5
        move.b  (a0)+,d5
        beq.s   .dn
        cmp.b   #'a',d5
        blo.s   .nl
        cmp.b   #'z',d5
        bhi.s   .nl
        sub.b   #32,d5
.nl:    cmp.b   #32,d5
        blo.s   .av
        cmp.b   #95,d5
        bhi.s   .av
        sub.w   #32,d5
        lsl.w   #3,d5
        lea     font_8x8,a1
        add.w   d5,a1
        lea     chunky_buf,a2
        move.w  d1,d6
        mulu.w  #640,d6
        add.l   d6,a2
        add.w   d0,a2
        moveq   #7,d6
.gy:    move.b  (a1)+,d7
        moveq   #7,d3
        move.l  a2,a3
.gx:    btst    d3,d7
        beq.s   .sk
        move.b  d4,(a3)
        move.b  d4,1(a3)
        move.b  d4,640(a3)
        move.b  d4,641(a3)
.sk:    addq.l  #2,a3
        dbf     d3,.gx
        lea     1280(a2),a2
        dbf     d6,.gy
.av:    add.w   #16,d0
        bra.s   .ch
.dn:    movem.l (sp)+,d0-d7/a0-a3
        rts

; Czcionka 8x8 -> 8x12 (kompaktowa dla INFO i stopki)
draw_str_1x:
        movem.l d0-d7/a0-a3,-(sp)
.ch:    moveq   #0,d5
        move.b  (a0)+,d5
        beq.s   .dn
        cmp.b   #'a',d5
        blo.s   .nl
        cmp.b   #'z',d5
        bhi.s   .nl
        sub.b   #32,d5
.nl:    cmp.b   #32,d5
        blo.s   .av
        cmp.b   #95,d5
        bhi.s   .av
        sub.w   #32,d5
        lsl.w   #3,d5
        lea     font_8x8,a1
        add.w   d5,a1
        lea     chunky_buf,a2
        move.w  d1,d6
        mulu.w  #640,d6
        add.l   d6,a2
        add.w   d0,a2
        moveq   #7,d6
.gy:    move.b  (a1)+,d7
        moveq   #7,d3
        move.l  a2,a3
.gx:    btst    d3,d7
        beq.s   .sk
        move.b  d4,(a3)
        move.b  d4,640(a3)
.sk:    addq.l  #1,a3
        dbf     d3,.gx
        lea     1280(a2),a2
        dbf     d6,.gy
.av:    addq.w  #8,d0
        bra.s   .ch
.dn:    movem.l (sp)+,d0-d7/a0-a3
        rts

        cnop    0,4
sel_idx:     dc.w 0
prev_joy_y:  dc.w 0
prev_key:    dc.b 0
need_redraw: dc.b 1
disp_bpl1:   dc.l 0
disp_bpl2:   dc.l 0
disp_bpl3:   dc.l 0
disp_bpl4:   dc.l 0
draw_bpl1:   dc.l 0
draw_bpl2:   dc.l 0
draw_bpl3:   dc.l 0
draw_bpl4:   dc.l 0
ret_val:     dc.l 0

menu_pal16:
{pal_asm}

txt_title: dc.b "UNIVERSAL PLAYER AGA",0
txt_sub:   dc.b "UNI_PLAY 5.0KB  |  V64L/V64Q 640x480@50  +  R32L 32-COL RASTER",0
txt_foot:  dc.b "JOY/ARROWS: WYBOR   FIRE/ENTER/1-5: START   ESC: AMIGADOS",0
txt_dos:   dc.b "EXIT TO DOS",0
dos_name:  dc.b "dos.library",0
cmd_file_path: dc.b "RAM:run_demo",0
{chr(10).join(lbl_lines)}
{chr(10).join(inf_lines)}
{chr(10).join(cmd_lines)}
        even
lbl_ptrs:   dc.l lbl_0,lbl_1,lbl_2,lbl_3,lbl_4
i1_ptrs:    dc.l i1_0,i1_1,i1_2,i1_3
i2_ptrs:    dc.l i2_0,i2_1,i2_2,i2_3
i3_ptrs:    dc.l i3_0,i3_1,i3_2,i3_3
cmd_ptrs:   dc.l cmd_0,cmd_1,cmd_2,cmd_3
thumb_ptrs: dc.l th_0,th_1,th_2,th_3

{gen_font_8x8_asm()}
        even
        include "gfx_astral_4bpl.i"
        section code,code
        even
{thumb_inc}

        section vec_fast,bss_p
        cnop    0,4
chunky_buf: ds.b 307200
        end
"""
        shutil.copy2(os.path.join(SRC_DIR, "gfx_astral_4bpl.i"), os.path.join(td, "gfx_astral_4bpl.i"))
        open(os.path.join(td, "demo_menu.s"), "w").write(asm)
        out = os.path.join(STAGE, "DEMO_MENU")
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "demo_menu.s", "-o", out), cwd=td, check=True)
        os.chmod(out, 0o755)
        print(f"    OK DEMO_MENU v2.0: {os.path.getsize(out)/1024:.1f} KB (8 miniaturek wbudowanych!)", flush=True)

def pack_hdf():
    startup_txt = "DEMO_MENU\n"

    total_mb = sum(os.path.getsize(os.path.join(STAGE, f)) for f in os.listdir(STAGE)) / (1024 * 1024)
    hdf_mb = max(32, int(math.ceil(total_mb + 5)))
    hdf_path = os.path.join(OUT_DIR, "VectorDemos_SCENOWY_THEA1200.hdf")
    if os.path.exists(hdf_path):
        os.remove(hdf_path)
    print(f"[2] Pakowanie {hdf_path} ({hdf_mb} MB, stage={total_mb:.2f} MB)...", flush=True)
    with tempfile.TemporaryDirectory() as td:
        st_tmp = os.path.join(td, "startup-sequence")
        part_hdf = os.path.join(td, "part.hdf")
        open(st_tmp, "w", encoding="ascii").write(startup_txt)
        subprocess.run(["truncate", "-s", f"{hdf_mb - 2}M", part_hdf], check=True)
        cmds = ["xdftool", part_hdf, "format", "ScenowyAGA", "ffs", "+", "boot", "install", "+", "makedir", "S", "+", "write", st_tmp, "S/startup-sequence"]
        for fn in sorted(os.listdir(STAGE)):
            cmds.extend(["+", "write", os.path.join(STAGE, fn), fn])
        subprocess.run(cmds, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["rdbtool", hdf_path, "create", f"size={hdf_mb}Mi", "+", "init", "+", "addimg", part_hdf, "bootable=True", "max_transfer=0x1fe00"], check=True, stdout=subprocess.DEVNULL)
    af_cfg = "/run/media/malek69/AGS/AstralFrontier_Solaris_AGA_PL.cfg"
    dst_cfg = os.path.join(OUT_DIR, "VectorDemos_SCENOWY_THEA1200.cfg")
    if os.path.exists(af_cfg):
        shutil.copy2(af_cfg, dst_cfg)
    print(f"    GOTOWE! {hdf_path} ({hdf_mb} MB)", flush=True)

if __name__ == "__main__":
    build_menu_v2()
    if "--pack" in sys.argv:
        pack_hdf()
