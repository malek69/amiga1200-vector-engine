#!/usr/bin/env python3
import glob, hashlib, os, shutil, struct, subprocess, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha

SLAVE = """        machine 68020
        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0036
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    $00780000
        dc.w    _n-ws,_c-ws,_i-ws,0
        dc.l    0
        dc.w    0,0
_n:     dc.b    "Median AGA 640x480",0
_c:     dc.b    "malek69 (Haujobb / 1998) Gemini AI (2026)",0
_i:     dc.b    "AGA 640x480 | Clean Paula DMA Audio",10,"THEA1200 / Amiga 1200 WHDLoad Release",10,"Press Fire / LMB / ESC to Exit",0
_e:     dc.b    "MEDIAN_A1200",0
        even
rl:     dc.l    0
hb:     dcb.l   8,0
_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        lea     $1000.w,a6
        move.l  a6,4.w
        move.w  #$0003,296(a6)
        move.w  #$4ef9,-30(a6)
        lea     s_sup(pc),a0
        move.l  a0,-28(a6)
        move.w  #$4ef9,-132(a6)
        lea     s_rts(pc),a0
        move.l  a0,-130(a6)
        move.w  #$4ef9,-138(a6)
        move.l  a0,-136(a6)
        move.w  #$4ef9,-414(a6)
        move.l  a0,-412(a6)
        move.w  #$4ef9,-552(a6)
        lea     s_opn(pc),a0
        move.l  a0,-550(a6)
        lea     $1400.w,a3
        lea     s_cop(pc),a0
        move.l  a0,38(a3)
        move.w  #$4ef9,-222(a3)
        lea     s_rts(pc),a0
        move.l  a0,-220(a3)
        move.w  #$4ef9,-456(a3)
        move.l  a0,-454(a3)
        move.w  #$4ef9,-462(a3)
        move.l  a0,-460(a3)
        move.w  #$4ef9,-270(a3)
        lea     s_tof(pc),a0
        move.l  a0,-268(a3)
        ; Wyzeruj Chip RAM $00040000..$001F0000
        lea     $00040000,a0
        move.l  #(1769472/4)-1,d0
.cl_c:  clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .cl_c
        ; Ustaw bazy 6 sekcji (z bezpiecznym odstepem 32 KB pod buforem ekranu)
        lea     ws(pc),a1
        move.l  $20(a1),d4
        lea     hb(pc),a3
        move.l  d4,(a3)+               ; Hunk 0: ExpMem (code + 100% klatek)
        move.l  #$00040000,(a3)+       ; Hunk 1: Chip RAM (Copperlista)
        move.l  #$00040050,(a3)+       ; Hunk 2: Chip RAM (bpl_buf_a + bpl_buf_b)
        move.l  #$0006E000,(a3)+       ; Hunk 3: Chip RAM (audio PCM)
        move.l  #$001E9000,(a3)+       ; Hunk 4: Chip RAM (aud_buf)
        move.l  d4,d0
        add.l   #$005C0000,d0
        move.l  d0,(a3)+               ; Hunk 5: ExpMem (vec_fast BSS)
        ; Wczytaj Hunk 0, Hunk 1, Hunk 3 z pliku
        move.l  #{H0_SZ},d0
        move.l  #{H0_OFF},d1
        lea     _e(pc),a0
        move.l  hb(pc),a1
        jsr     76(a2)
        move.l  #{H1_SZ},d0
        move.l  #{H1_OFF},d1
        lea     _e(pc),a0
        move.l  #$00040000,a1
        jsr     76(a2)
        move.l  #{H3_SZ},d0
        move.l  #{H3_OFF},d1
        lea     _e(pc),a0
        move.l  #$0006E000,a1
        jsr     76(a2)
        ; Wczytaj i wykonaj relokacje Hunk 0
        move.l  #{R0_SZ},d0
        move.l  #{R0_OFF},d1
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #$00660000,a1
        jsr     76(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #$00660000,a0
        lea     hb(pc),a3
        move.l  hb(pc),a1
.dr:    move.l  (a0)+,d7
        beq.s   .rn
        move.l  (a0)+,d0
        move.l  (a3,d0.w*4),d2
.rl:    move.l  (a0)+,d4
        add.l   d2,(a1,d4.l)
        subq.l  #1,d7
        bne.s   .rl
        bra.s   .dr
.rn:    movec   cacr,d0
        or.w    #$0808,d0
        movec   d0,cacr
        move.l  hb(pc),a0
        jsr     (a0)
        pea     -1.w
        move.l  rl(pc),a0
        jmp     4(a0)
s_opn:  move.l  #$1400,d0
s_rts:  rts
s_sup:  moveq   #0,d0
        rts
s_tof:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   s_tof
        rts
s_cop:  dc.l    $01000200,$fffffffe
        end
"""

usb = "/run/media/malek69/EBF6-F1CB"
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")
with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(os.path.join(od, "MedianA1200_AGA_THEA1200_FSUAE.zip")) as zf: zf.extractall(td)
    ep = os.path.join(td, "MedianA1200_AGA", "MEDIAN_A1200")
    raw = bytearray(open(ep, "rb").read())
    idx = raw.find(b"\x3b\x7c\x00\x36\x00\xa8")
    if idx != -1:
        raw[idx+2:idx+4] = b"\x00\x18"; raw[idx+8:idx+10] = b"\x00\x18"
    open(ep, "wb").write(raw)

    n_h = struct.unpack(">I", raw[8:12])[0]
    pos = 20 + n_h * 4
    offsets, rels, cur_h = {}, {}, 0
    while cur_h < n_h and pos < len(raw):
        ht = struct.unpack(">I", raw[pos:pos+4])[0] & 0xffff; pos += 4
        if ht in (0x3e9, 0x3ea):
            sz = struct.unpack(">I", raw[pos:pos+4])[0] * 4; pos += 4
            offsets[cur_h] = (pos, sz); pos += sz
        elif ht == 0x3eb: pos += 4
        elif ht == 0x3ec:
            ro = pos
            while True:
                cnt = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4
                if cnt == 0: break
                pos += 4 + cnt * 4
            rels[cur_h] = (ro, pos - ro)
        elif ht == 0x3f2: cur_h += 1

    open(f"{td}/slv.s", "w").write(SLAVE.format(
        H0_OFF=offsets[0][0], H0_SZ=offsets[0][1],
        H1_OFF=offsets[1][0], H1_SZ=offsets[1][1],
        H3_OFF=offsets[3][0], H3_SZ=offsets[3][1],
        R0_OFF=rels[0][0], R0_SZ=rels[0][1]
    ))
    slv_bin = f"{td}/MedianA1200_AGA.slave"
    subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", slv_bin), cwd=td, check=True)
    pr = f"{td}/pkg"; pd = f"{pr}/MedianA1200_AGA"; os.makedirs(pd, exist_ok=True)
    shutil.copy2(ep, f"{pd}/MEDIAN_A1200"); shutil.copy2(slv_bin, f"{pd}/MedianA1200_AGA.slave")
    open(f"{pr}/MedianA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
    open(f"{pd}/MedianA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
    for dst in [os.path.join(od, "MedianA1200_AGA_THEA1200.lha"), os.path.join(usb, "MedianA1200_AGA_THEA1200.lha")]: mk_lha(dst, pr)
    print("OK: czysty Median 640x480 gotowy!")

for u in glob.glob(os.path.expanduser("~/.var/app/com.blitterstudio.amiberry/data/amiberry/*/save-data/Autoboot/*.uae")): os.remove(u)
xml_path = os.path.join(usb, "THEA1200", "whdboot", "game-data", "whdload_db.xml")
xml = open(xml_path, encoding="utf-8", errors="ignore").read()
if "<!-- CUSTOM_MALEK69_START -->" in xml:
    xml = xml[:xml.index("<!-- CUSTOM_MALEK69_START -->")] + xml[xml.index("<!-- CUSTOM_MALEK69_END -->")+len("<!-- CUSTOM_MALEK69_END -->\n"):]
entries = ["<!-- CUSTOM_MALEK69_START -->\n"]
for fn in sorted(os.listdir(usb)):
    if not fn.lower().endswith(".lha"): continue
    arc = os.path.join(usb, fn); sha1 = hashlib.sha1(open(arc, "rb").read()).hexdigest()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["lha", "x", "-q", arc], cwd=d, check=True)
        folders = [x for x in os.listdir(d) if os.path.isdir(f"{d}/{x}")]
        if not folders: continue
        sub = folders[0]; slaves = [x for x in os.listdir(f"{d}/{sub}") if x.lower().endswith(".slave")]
        if not slaves: continue
        base = fn[:-4]
        entries.append(f'        <game filename="{base}" sha1="{sha1}"><name>{base}</name><subpath>{sub}</subpath><slave_count>1</slave_count><slave_default>{slaves[0]}</slave_default><slave_libraries>False</slave_libraries><slave number="1"><filename>{slaves[0]}</filename><datapath /><custom></custom></slave><hardware>CHIPSET=AGA\nCPU=68040\nJIT=TRUE\nFAST_RAM=8\nPRIMARY_CONTROL=JOYSTICK\nPORT0=MOUSE\nPORT1=JOY\nSCREEN_AUTOHEIGHT=FALSE\nSCREEN_HEIGHT=540\nSCREEN_CENTERH=SMART\nSCREEN_CENTERV=NONE</hardware></game>\n')
entries.append("<!-- CUSTOM_MALEK69_END -->\n")
open(xml_path, "w", encoding="utf-8").write(xml.replace("</whdbooter>", "".join(entries) + "</whdbooter>", 1))
for sd in ["WHDBoot/game-data", "whdboot/game-data"]:
    ld = os.path.expanduser(f"~/.var/app/com.blitterstudio.amiberry/data/amiberry/{sd}"); os.makedirs(ld, exist_ok=True); shutil.copy2(xml_path, os.path.join(ld, "whdload_db.xml"))
