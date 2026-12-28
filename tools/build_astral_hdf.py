#!/usr/bin/env python3
"""
build_astral_hdf.py - Buduje kompletny bootowalny obraz HDF RDB (THEA1200)
z wybierałką dem (DEMO_MENU) i 5 demami w trybie graficznym
IDENTYCZNYM jak Astral Frontier: Solaris AGA v2.0.9 (640x480 PAL HIRES LACE + LOF).
"""
import math, os, shutil, struct, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "tools", "demo_640p_src")
OUT_DIR = os.path.join(REPO, "releases", "v2.0.9_astral_hdf")
SCRATCH = "/home/malek69/.gemini/antigravity/brain/d03549f9-e4ba-441e-b9c2-b2a9dd2143a1/scratch"
EON_SRC = "/home/malek69/freespace2-thea1200/engine/eon_poly_player.i"

sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.join(REPO, "archive", "tools"))
import build_640p_demos as b640
import build_fluke_demo as f1
import build_fluke2_demo as f2

def gen_font_8x8_asm():
    """Generuje czysta tablice czcionki 8x8 ASCII (32..95) z PIL/ImageDraw lub prostego wbudowanego bitmap fontu."""
    from PIL import Image, ImageDraw, ImageFont
    font = None
    for cand in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationMono-Bold.ttf",
    ]:
        if os.path.exists(cand):
            font = ImageFont.truetype(cand, 9)
            break
    if font is None:
        font = ImageFont.load_default()

    lines = ["font_8x8:"]
    for code in range(32, 96):
        ch = chr(code)
        img = Image.new("L", (8, 8), 0)
        d = ImageDraw.Draw(img)
        d.text((0, -1), ch, fill=255, font=font)
        rows = []
        for y in range(8):
            b = 0
            for x in range(8):
                if img.getpixel((x, y)) >= 96:
                    b |= (1 << (7 - x))
            rows.append(f"${b:02x}")
        lines.append(f"        dc.b {','.join(rows)}  ; {code} '{ch if ch != chr(39) else 'APOS'}'")
    return "\n".join(lines) + "\n"

DEMO_MENU_ASM = """
        machine 68020
        section code,code

NUM_ITEMS equ 6

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   .fail_ret

        lea     menu_pal16,a0
        bsr.w   load_fluke_pal16
        clr.w   sel_idx
        clr.w   prev_joy_y
        clr.b   prev_key
        move.b  #1,need_redraw
        bsr.w   wait_vbl
        ; Czekaj chwile zeby puszczono przycisk po wyjsciu z poprzedniego dema
        moveq   #12,d7
.deb:   bsr.w   wait_vbl
        dbf     d7,.deb

.loop:
        tst.b   need_redraw
        beq.s   .no_rd
        clr.b   need_redraw
        bsr.w   draw_menu
        move.b  #1,swap_ready
.no_rd:
        bsr.w   wait_vbl

        ; 1. Klawiatura (rawkey)
        move.b  $bfec01,d0
        cmp.b   prev_key(pc),d0
        beq.s   .no_key
        move.b  d0,prev_key
        ; Dekoduj rawkey Amigi: ~(ror.b #1, d0)
        not.b   d0
        ror.b   #1,d0
        tst.b   d0
        bmi.s   .no_key                 ; bit 7 = puszczenie klawisza
        cmp.b   #$4c,d0                 ; UP arrow
        beq.w   .move_up
        cmp.b   #$4d,d0                 ; DOWN arrow
        beq.w   .move_dn
        cmp.b   #$44,d0                 ; RETURN
        beq.w   .confirm
        cmp.b   #$40,d0                 ; SPACE
        beq.w   .confirm
        cmp.b   #$45,d0                 ; ESC -> exit
        beq.w   .exit_dos
        ; Klawisze 1..6 (rawkey $01..$06)
        cmp.b   #$01,d0
        blo.s   .no_key
        cmp.b   #$06,d0
        bhi.s   .no_key
        subq.b  #1,d0
        ext.w   d0
        move.w  d0,sel_idx
        bra.w   .confirm
.no_key:
        ; 2. Joystick Port 1 (JOY1DAT = $dff00c)
        move.w  CUSTOM+$00c,d0
        move.w  d0,d1
        lsr.w   #1,d1
        eor.w   d0,d1
        moveq   #0,d2                   ; -1 gora, +1 dol
        btst    #8,d1
        beq.s   .no_ju
        moveq   #-1,d2
.no_ju: btst    #0,d1
        beq.s   .no_jd
        moveq   #1,d2
.no_jd: cmp.w   prev_joy_y(pc),d2
        beq.s   .no_jc
        move.w  d2,prev_joy_y
        tst.w   d2
        bmi.s   .move_up
        bgt.s   .move_dn
.no_jc:
        ; 3. Fire (Port 1) lub LMB (Port 0)
        btst    #7,CIAAPRA
        beq.s   .confirm
        btst    #6,CIAAPRA
        beq.s   .confirm
        bra.w   .loop

.move_up:
        move.w  sel_idx(pc),d0
        subq.w  #1,d0
        bpl.s   .mu_ok
        moveq   #NUM_ITEMS-1,d0
.mu_ok: move.w  d0,sel_idx
        move.b  #1,need_redraw
        bra.w   .loop

.move_dn:
        move.w  sel_idx(pc),d0
        addq.w  #1,d0
        cmp.w   #NUM_ITEMS,d0
        blo.s   .md_ok
        moveq   #0,d0
.md_ok: move.w  d0,sel_idx
        move.b  #1,need_redraw
        bra.w   .loop

.exit_dos:
        moveq   #0,d0
        bra.s   .done

.confirm:
        move.w  sel_idx(pc),d0
        cmp.w   #NUM_ITEMS-1,d0
        beq.s   .exit_dos
        addq.w  #1,d0                   ; zwraca 1..5
        ext.l   d0
.done:
        move.l  d0,-(sp)
        bsr.w   sys_restore
        move.l  (sp)+,d0
        movem.l (sp)+,d0-a6             ; UWAGA: nie nadpisuj d0!
        ; Zamiast tego zwracamy d0 poprawnie ponizej
.fail_ret:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

; ----------------------------------------------------------------------------
; draw_menu - Rysuje cale menu 640x480 do chunky_buf i konwertuje C2P 4 bpl
; ----------------------------------------------------------------------------
draw_menu:
        movem.l d0-d7/a0-a4,-(sp)
        ; Wyczysc chunky_buf kolorem 0 (ciemny granat)
        lea     chunky_buf,a0
        move.w  #(640*480/16)-1,d0
        moveq   #0,d1
.cm_lp: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cm_lp

        ; Gorny i dolny pasek ozdobny (kolor 4 = cyjan, kolor 5 = niebieski)
        move.w  #20,d0
        move.w  #20,d1
        move.w  #600,d2
        move.w  #84,d3
        moveq   #1,d4                   ; ciemny panel naglowka
        bsr.w   fill_rect
        move.w  #20,d0
        move.w  #20,d1
        move.w  #600,d2
        move.w  #4,d3
        moveq   #4,d4                   ; cyjanowa linia gorna
        bsr.w   fill_rect
        move.w  #20,d0
        move.w  #100,d1
        move.w  #600,d2
        move.w  #4,d3
        moveq   #4,d4                   ; cyjanowa linia dolna
        bsr.w   fill_rect

        ; Tytul
        lea     txt_title(pc),a0
        move.w  #72,d0
        move.w  #36,d1
        moveq   #7,d4                   ; bialy
        bsr.w   draw_str_2x
        lea     txt_sub(pc),a0
        move.w  #64,d0
        move.w  #68,d1
        moveq   #4,d4                   ; cyjan
        bsr.w   draw_str_2x

        ; Lista 6 pozycji menu
        moveq   #0,d6
.it_lp:
        move.w  d6,d1
        mulu.w  #44,d1
        add.w   #132,d1                 ; y pozycji
        cmp.w   sel_idx(pc),d6
        bne.s   .not_sel
        ; Podswietlony pasek (kolor 3 = zloty/bursztynowy + strzalka >)
        movem.l d1/d6,-(sp)
        move.w  #36,d0
        subq.w  #6,d1
        move.w  #568,d2
        move.w  #32,d3
        moveq   #2,d4                   ; podswietlenie granatowo-niebieskie
        bsr.w   fill_rect
        move.w  #36,d0
        move.w  #132-6,d1
        move.w  d6,d7
        mulu.w  #44,d7
        add.w   d7,d1
        move.w  #6,d2
        move.w  #32,d3
        moveq   #6,d4                   ; zloty marker z lewej
        bsr.w   fill_rect
        movem.l (sp)+,d1/d6
        moveq   #6,d4                   ; zloty tekst
        bra.s   .dr_txt
.not_sel:
        moveq   #8,d4                   ; jasnoszary tekst
.dr_txt:
        lea     item_ptrs(pc),a1
        move.l  (a1,d6.w*4),a0
        move.w  #56,d0
        bsr.w   draw_str_2x
        addq.w  #1,d6
        cmp.w   #NUM_ITEMS,d6
        blo.s   .it_lp

        ; Stopka
        move.w  #20,d0
        move.w  #416,d1
        move.w  #600,d2
        move.w  #4,d3
        moveq   #4,d4
        bsr.w   fill_rect
        lea     txt_foot(pc),a0
        move.w  #56,d0
        move.w  #436,d1
        moveq   #7,d4
        bsr.w   draw_str_2x

        bsr.w   c2p_640x480_4bpl
        movem.l (sp)+,d0-d7/a0-a4
        rts

; fill_rect: d0=x, d1=y, d2=w, d3=h, d4=color
fill_rect:
        movem.l d0-d5/a0-a1,-(sp)
        lea     chunky_buf,a0
        move.w  d1,d5
        mulu.w  #640,d5
        add.l   d5,a0
        add.w   d0,a0
        subq.w  #1,d3
.fr_y:  move.l  a0,a1
        move.w  d2,d5
        subq.w  #1,d5
.fr_x:  move.b  d4,(a1)+
        dbf     d5,.fr_x
        lea     640(a0),a0
        dbf     d3,.fr_y
        movem.l (sp)+,d0-d5/a0-a1
        rts

; draw_str_2x: a0=cstr, d0=x, d1=y, d4=color (kazdy znak 8x8 -> 16x16 px!)
draw_str_2x:
        movem.l d0-d7/a0-a3,-(sp)
.ch_lp: moveq   #0,d5
        move.b  (a0)+,d5
        beq.s   .ds_dn
        cmp.b   #'a',d5
        blo.s   .no_lc
        cmp.b   #'z',d5
        bhi.s   .no_lc
        sub.b   #32,d5
.no_lc: cmp.b   #32,d5
        blo.s   .adv
        cmp.b   #95,d5
        bhi.s   .adv
        sub.w   #32,d5
        lsl.w   #3,d5
        lea     font_8x8,a1
        add.w   d5,a1

        lea     chunky_buf,a2
        move.w  d1,d6
        mulu.w  #640,d6
        add.l   d6,a2
        add.w   d0,a2
        moveq   #7,d6                   ; 8 wierszy fontu (kazdy x2 = 16 linii!)
.gy:    move.b  (a1)+,d7
        moveq   #7,d3
        move.l  a2,a3
.gx:    btst    d3,d7
        beq.s   .skp
        move.b  d4,(a3)
        move.b  d4,1(a3)
        move.b  d4,640(a3)
        move.b  d4,641(a3)
.skp:   addq.l  #2,a3
        dbf     d3,.gx
        lea     1280(a2),a2
        dbf     d6,.gy
.adv:   add.w   #16,d0
        bra.s   .ch_lp
.ds_dn: movem.l (sp)+,d0-d7/a0-a3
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
        dc.l    $060a18                 ; 0: ciemny granat (tlo)
        dc.l    $0f1a38                 ; 1: panel naglowka
        dc.l    $1a3268                 ; 2: podswietlenie wyboru
        dc.l    $244488                 ; 3: rezerwa
        dc.l    $38d4ff                 ; 4: jasny cyjan (ramka)
        dc.l    $ff4888                 ; 5: neonowy roz
        dc.l    $ffd848                 ; 6: zloty (aktywny wybor)
        dc.l    $f4f8ff                 ; 7: bialy
        dc.l    $9cb0d0                 ; 8: jasnoszary
        dc.l    $40d070,$f07030,$6080ff,$b060ff,$30b0a0,$90a0b0,$ffffff

txt_title: dc.b "VECTOR DEMOS AGA 640x480",0
txt_sub:   dc.b "THEA1200 PAL LACE (ASTRAL V2.0.9)",0
txt_foot:  dc.b "JOY/ARROWS  FIRE/ENTER/1-6  ESC=EXIT",0
it_1:      dc.b "1. BAD APPLE!!     (14.6 KHZ)",0
it_2:      dc.b "2. MEDIAN          (16.5 KHZ)",0
it_3:      dc.b "3. INTRINSIC GR.   (FULL 14.9 KHZ)",0
it_4:      dc.b "4. FLUKE TRIBUTE   (16 COL. STEREO)",0
it_5:      dc.b "5. FLUKE II 3D     (16 COL. STEREO)",0
it_6:      dc.b "6. EXIT TO AMIGADOS",0
        even
item_ptrs:
        dc.l    it_1,it_2,it_3,it_4,it_5,it_6

FONT_8X8_PLACEHOLDER

        include "gfx_astral_4bpl.i"

        section vec_fast,bss_p
        cnop    0,4
chunky_buf: ds.b 307200
        end
"""

# Poprawka powrotu d0 w .done (bez nadpisania przez movem.l):
DEMO_MENU_ASM = DEMO_MENU_ASM.replace(
"""        move.l  d0,-(sp)
        bsr.w   sys_restore
        move.l  (sp)+,d0
        movem.l (sp)+,d0-a6             ; UWAGA: nie nadpisuj d0!
        ; Zamiast tego zwracamy d0 poprawnie ponizej
.fail_ret:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts""",
"""        move.l  d0,ret_val
        bsr.w   sys_restore
        movem.l (sp)+,d0-a6
        move.l  ret_val(pc),d0
        rts
.fail_ret:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts"""
)

FLUKE_ASTRAL_ASM = """
        machine 68020
        section code,code

start:
        movem.l d0-a6,-(sp)
        bsr.w   sys_takeover
        tst.l   d0
        beq.w   exit_program

        lea     fluke_pal16,a0
        bsr.w   load_fluke_pal16
        bsr.w   setup_paula_stereo
        clr.l   vbl_tick

mainloop:
        lea     chunky_buf,a0
        move.w  #(640*480/16)-1,d0
        moveq   #0,d1
        cnop    0,4
.cl_lp: move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        move.l  d1,(a0)+
        dbf     d0,.cl_lp

        move.l  vbl_tick(pc),d0
        moveq   #0,d1
        move.w  fluke_frame_count,d1
        cmp.l   d1,d0
        blo.s   .f_ok
        moveq   #0,d0
        clr.l   vbl_tick
.f_ok:
        lea     fluke_frame_table,a1
        lsl.l   #2,d0
        move.l  (a1,d0.l),a2
        moveq   #0,d4
        moveq   #0,d5
        bsr.w   af_play_eon_scene

        bsr.w   c2p_640x480_4bpl
        move.b  #1,swap_ready
        bsr.w   wait_vbl

        btst    #6,$bfe001
        beq.s   shutdown
        btst    #7,$bfe001
        beq.s   shutdown
        cmp.b   #$75,$bfec01
        bne.w   mainloop

shutdown:
        bsr.w   sys_restore
exit_program:
        movem.l (sp)+,d0-a6
        moveq   #0,d0
        rts

setup_paula_stereo:
        bset    #1,$bfe201
        bclr    #1,$bfe001
        lea     $dff000,a5
        move.w  #$0780,$09a(a5)
        move.w  #$000f,$096(a5)
        move.l  #pcm_left_start,$0a0(a5)
        move.l  #pcm_right_start,$0b0(a5)
        move.l  #pcm_right_start,$0c0(a5)
        move.l  #pcm_left_start,$0d0(a5)
        move.w  #(pcm_left_end-pcm_left_start)/2,d0
        move.w  d0,$0a4(a5)
        move.w  d0,$0b4(a5)
        move.w  d0,$0c4(a5)
        move.w  d0,$0d4(a5)
        move.w  #PAULA_PER,d0
        move.w  d0,$0a6(a5)
        move.w  d0,$0b6(a5)
        move.w  d0,$0c6(a5)
        move.w  d0,$0d6(a5)
        move.w  #48,d0
        move.w  d0,$0a8(a5)
        move.w  d0,$0b8(a5)
        move.w  d0,$0c8(a5)
        move.w  d0,$0d8(a5)
        move.w  #$820f,$096(a5)
        rts

        cnop    0,4
disp_bpl1: dc.l 0
disp_bpl2: dc.l 0
disp_bpl3: dc.l 0
disp_bpl4: dc.l 0
draw_bpl1: dc.l 0
draw_bpl2: dc.l 0
draw_bpl3: dc.l 0
draw_bpl4: dc.l 0

RECIP_TABLE_PLACEHOLDER

        include "gfx_astral_4bpl.i"
        section code,code
        include "eon_poly_player.i"
        section code,code
        include "fluke_data.i"

        section audio_chip,data_c
        cnop    0,4
pcm_left_start:
        incbin  "fluke_audio_l.raw"
pcm_left_end:
        cnop    0,4
pcm_right_start:
        incbin  "fluke_audio_r.raw"
pcm_right_end:

        section vec_fast,bss_p
        cnop    0,4
af_dyn_poly: ds.w 128
chunky_buf:  ds.b 307200
        end
"""

def init_recip_asm():
    vals = ["0"] + [str((1 << 16) // dy) for dy in range(1, 516)]
    lines = ["recip_table_32:"]
    for i in range(0, len(vals), 16):
        lines.append("    dc.l " + ",".join(vals[i:i+16]))
    return "\n".join(lines)

def build_vec_demo(stage_dir, name, src_exe, src_w, src_h, anti_flicker=False):
    print(f"[1] Budowanie {name} (Astral 640x480 LACE + LOF)...", flush=True)
    seq, uniq_list, per, audio = b640.extract_and_scale(src_exe, src_w, src_h, 640, 480, anti_flicker=anti_flicker)
    print(f"    klatki={len(seq)} (uniq={len(uniq_list)}), audio={len(audio)}B @ {3546895/per:.1f}Hz", flush=True)
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(SRC_DIR):
            shutil.copy2(os.path.join(SRC_DIR, f), os.path.join(td, f))
        b640.write_scene_data(os.path.join(td, "scene_data.i"), seq, uniq_list, per)
        open(os.path.join(td, "demo_audio.raw"), "wb").write(audio)
        out = os.path.join(stage_dir, name)
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "main_astral_2bpl.s", "-o", out), cwd=td, check=True)
        os.chmod(out, 0o755)
        print(f"    OK {name}: {os.path.getsize(out)/1024/1024:.2f} MB", flush=True)

def build_fluke_demo(stage_dir, name, pal, frames, per, dur_sec, gen_audio_fn):
    print(f"[2] Budowanie {name} (Astral 640x480 LACE + LOF, 16 kol. Stereo)...", flush=True)
    hz_r = 3546895.0 / per
    with tempfile.TemporaryDirectory() as td:
        gen_audio_fn(os.path.join(td, "fluke_audio_l.raw"), os.path.join(td, "fluke_audio_r.raw"), hz=hz_r, duration_sec=dur_sec)
        shutil.copy2(os.path.join(SRC_DIR, "gfx_astral_4bpl.i"), os.path.join(td, "gfx_astral_4bpl.i"))
        raw_ep = open(EON_SRC).read().replace("af_dyn_poly(pc)", "af_dyn_poly")
        raw_ep = raw_ep.replace("mulu.w  #320,d7", "mulu.w  #640,d7").replace("lea     320(a0),a0", "lea     640(a0),a0")
        raw_ep = raw_ep.replace("cmp.w   #255,d1", "cmp.w   #479,d1").replace("cmp.w   #319,d3", "cmp.w   #639,d3")
        raw_ep = raw_ep.replace("cmp.w   #319,d5", "cmp.w   #639,d5").replace("move.w  #319,d5", "move.w  #639,d5")
        old_div = """        move.w  8(sp),d0                ; x2\n        move.w  4(sp),d2                ; x1\n        sub.w   d2,d0                   ; x2 - x1\n        swap    d0\n        clr.w   d0\n        divs.l  d7,d0                   ; step_short_bot (d0.l)"""
        new_mul = """        cmp.w   #512,d7\n        ble.s   .dy3\n        move.w  #512,d7\n.dy3:   move.l  (a3,d7.w*4),d2\n        move.w  8(sp),d0\n        sub.w   4(sp),d0\n        ext.l   d0\n        muls.l  d2,d0\n        move.w  4(sp),d2"""
        raw_ep = raw_ep.replace(old_div, new_mul, 1)
        open(os.path.join(td, "eon_poly_player.i"), "w").write(raw_ep)

        dlines = ["        even", "fluke_pal16:"]
        for r, g, b in pal[:16]:
            dlines.append(f"        dc.l ${(int(r)<<16)|(int(g)<<8)|int(b):06x}")
        dlines.append(f"fluke_frame_count: dc.w {len(frames)}")
        dlines.append("fluke_frame_table:")
        for i in range(len(frames)):
            dlines.append(f"        dc.l fk_f{i}")
        for i, polys in enumerate(frames):
            dlines.append(f"fk_f{i}:")
            for col, pts in polys:
                c16 = max(1, min(15, int(col)))
                spts = [(max(2, min(637, int(round(x * 2.0)))), max(2, min(477, int(round(y * 1.875))))) for x, y in pts]
                dlines.append(f"        dc.w {c16},{len(spts)}," + ",".join(f"{x},{y}" for x, y in spts))
            dlines.append("        dc.w -1")
        open(os.path.join(td, "fluke_data.i"), "w").write("\n".join(dlines) + "\n")
        open(os.path.join(td, "fluke_main.s"), "w").write(FLUKE_ASTRAL_ASM.replace("PAULA_PER", str(per)).replace("RECIP_TABLE_PLACEHOLDER", init_recip_asm()))
        out = os.path.join(stage_dir, name)
        subprocess.run(("vasmm68k_mot", "-m68020", "-DFULL_RES", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "fluke_main.s", "-o", out), cwd=td, check=True)
        os.chmod(out, 0o755)
        print(f"    OK {name}: {os.path.getsize(out)/1024:.0f} KB", flush=True)

def build_menu(stage_dir):
    print("[3] Budowanie DEMO_MENU (wybieralka 640x480 Astral LACE + LOF)...", flush=True)
    with tempfile.TemporaryDirectory() as td:
        shutil.copy2(os.path.join(SRC_DIR, "gfx_astral_4bpl.i"), os.path.join(td, "gfx_astral_4bpl.i"))
        open(os.path.join(td, "demo_menu.s"), "w").write(DEMO_MENU_ASM.replace("FONT_8X8_PLACEHOLDER", gen_font_8x8_asm()))
        out = os.path.join(stage_dir, "DEMO_MENU")
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "demo_menu.s", "-o", out), cwd=td, check=True)
        os.chmod(out, 0o755)
        print(f"    OK DEMO_MENU: {os.path.getsize(out)} B", flush=True)

def pack_hdf(stage_dir, hdf_path, size_mb=46):
    print(f"[4] Pakowanie bootowalnego HDF RDB ({size_mb} MB): {hdf_path}", flush=True)
    startup = """FailAt 21
Lab LOOP
DEMO_MENU
If $RC EQ 1
  BADAPPLE_A1200
  Skip BACK LOOP
EndIf
If $RC EQ 2
  MEDIAN_A1200
  Skip BACK LOOP
EndIf
If $RC EQ 3
  IntrinsicGravity
  Skip BACK LOOP
EndIf
If $RC EQ 4
  FLUKE_A1200
  Skip BACK LOOP
EndIf
If $RC EQ 5
  FLUKE2_A1200
  Skip BACK LOOP
EndIf
"""
    if os.path.exists(hdf_path):
        os.remove(hdf_path)
    with tempfile.TemporaryDirectory() as td:
        st_tmp = os.path.join(td, "startup-sequence")
        part_hdf = os.path.join(td, "part.hdf")
        open(st_tmp, "w", encoding="ascii").write(startup)
        part_mb = size_mb - 2
        subprocess.run(["truncate", "-s", f"{part_mb}M", part_hdf], check=True)
        cmds = [
            "xdftool", part_hdf,
            "format", "VectorDemos", "ffs",
            "+", "boot", "install",
            "+", "makedir", "S",
            "+", "write", st_tmp, "S/startup-sequence",
        ]
        for fn in sorted(os.listdir(stage_dir)):
            cmds.extend(["+", "write", os.path.join(stage_dir, fn), fn])
        subprocess.run(cmds, check=True, stdout=subprocess.DEVNULL)
        subprocess.run([
            "rdbtool", hdf_path, "create", f"size={size_mb}Mi",
            "+", "init",
            "+", "addimg", part_hdf, "bootable=True", "max_transfer=0x1fe00"
        ], check=True, stdout=subprocess.DEVNULL)
    print(f"    OK HDF: {hdf_path} ({os.path.getsize(hdf_path)/1024/1024:.2f} MB)", flush=True)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stage = os.path.join(OUT_DIR, "_stage")
    if os.path.exists(stage): shutil.rmtree(stage)
    os.makedirs(stage)

    # 1. Dema wektorowe (wszystkie w najwyzszej jakosci HiRes512 -> 640x480!)
    build_vec_demo(stage, "BADAPPLE_A1200", os.path.join(SCRATCH, "ba512/BadappleA1200_AGA_060_HiRes512/BADAPPLE_A1200"), 640, 512, anti_flicker=True)
    build_vec_demo(stage, "MEDIAN_A1200", os.path.join(SCRATCH, "md512/MedianA1200_AGA_060_HiRes512/MEDIAN_A1200"), 640, 512, anti_flicker=False)
    build_vec_demo(stage, "IntrinsicGravity", os.path.join(SCRATCH, "ig512/Intrinsicgravity_060_HiRes512/IntrinsicGravity"), 640, 512, anti_flicker=False)

    # 2. Fluke 1 i Fluke 2 (16 kolorow 24-bit, Stereo Paula DMA)
    build_fluke_demo(stage, "FLUKE_A1200", f1.build_fluke_palette(), f1.generate_fluke_frames(720), 409, 15.0, f1.generate_stereo_audio)
    build_fluke_demo(stage, "FLUKE2_A1200", f2.build_fluke2_palette(), f2.generate_fluke2_frames(600), 328, 12.0, f2.generate_stereo_audio)

    # 3. Wybieralka dem DEMO_MENU
    build_menu(stage)

    # 4. Bootowalny obraz HDF RDB (rozmiar dopasowany do zawartosci + zapas)
    total_mb = sum(os.path.getsize(os.path.join(stage, f)) for f in os.listdir(stage)) / (1024 * 1024)
    hdf_mb = max(16, int(math.ceil(total_mb + 6)))
    hdf_path = os.path.join(OUT_DIR, "VectorDemos_AGA_THEA1200.hdf")
    pack_hdf(stage, hdf_path, size_mb=hdf_mb)

    # 5. Kopia sprawdzonego CFG z Astral Frontier (z THEA1200!)
    af_cfg = "/run/media/malek69/AGS/AstralFrontier_Solaris_AGA_PL.cfg"
    dst_cfg = os.path.join(OUT_DIR, "VectorDemos_AGA_THEA1200.cfg")
    if os.path.exists(af_cfg):
        shutil.copy2(af_cfg, dst_cfg)
        print(f"    OK CFG: {dst_cfg}", flush=True)

    print(f"\nGOTOWE! Katalog stage={total_mb:.2f} MB -> HDF={hdf_mb} MB")

if __name__ == "__main__":
    main()
