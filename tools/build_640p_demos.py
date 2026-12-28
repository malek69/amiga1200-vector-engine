#!/usr/bin/env python3
"""
build_640p_demos.py - Buduje dema AGA 640x480 Non-Interlaced @ 50.02 Hz (bez bugow)
na bazie czystego odtwarzacza tools/demo_640p_src/ i danych HiRes512.
"""
import hashlib, os, shutil, struct, subprocess, sys, tempfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "tools", "demo_640p_src")
OUT_DIR = os.path.join(REPO, "releases", "v2.0.9_640x480p")
SCRATCH = "/home/malek69/.gemini/antigravity/brain/d03549f9-e4ba-441e-b9c2-b2a9dd2143a1/scratch"

def mk_ico(it, dt=None, tt=None):
    hdr = struct.pack(">HH", 0xE310, 1)
    gad = struct.pack(">IhhhhHHHIIIIIHI", 0, 0, 0, 32, 16, 4, 3, 1, 1, 0, 0, 0, 0, 0, 0)
    body = struct.pack(">BBIIIIIII", it, 0, 1, 1, 0x80000000, 0x80000000, 0, 0, 8192)
    img = struct.pack(">hhhhhIBBI", 0, 0, 32, 16, 1, 1, 1, 0, 0) + (bytes((255, 0, 255, 0)) * 16)
    out = bytearray(hdr + gad + body + img)
    bs = lambda s: struct.pack(">I", len(s) + 1) + s.encode("ascii") + b"\x00"
    if dt: out += bs(dt)
    if tt:
        out += struct.pack(">I", (len(tt) + 1) * 4)
        for t in tt: out += bs(t)
    return bytes(out)

def mk_lha(lp, rf):
    if os.path.exists(lp): os.remove(lp)
    items = sorted(os.listdir(rf))
    subprocess.run(("lha", "ao1w=/tmp", os.path.abspath(lp)) + tuple(items), cwd=rf, check=True)

def mk_zip(zp, rf):
    if os.path.exists(zp): os.remove(zp)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(rf):
            dirs.sort()
            for fn in sorted(files):
                fp = os.path.join(root, fn)
                zf.write(fp, os.path.relpath(fp, rf))

def parse_hunks(path):
    raw = open(path, "rb").read()
    n = struct.unpack(">I", raw[8:12])[0]
    sizes = [struct.unpack(">I", raw[20 + i*4 : 24 + i*4])[0] for i in range(n)]
    pos = 20 + n * 4
    out, ch, cur = [], 0, None
    while ch < n and pos < len(raw):
        ht = struct.unpack(">I", raw[pos : pos+4])[0] & 0x3fffffff; pos += 4
        if ht in (0x3e9, 0x3ea):
            nl = struct.unpack(">I", raw[pos : pos+4])[0]; pos += 4
            cur = {"type": ht, "off": pos, "data": raw[pos : pos + nl*4], "mem": sizes[ch] >> 30, "size": (sizes[ch] & 0x3fffffff) * 4, "rel": [], "rel_off": 0, "rel_sz": 0}
            pos += nl * 4
        elif ht == 0x3eb:
            nl = struct.unpack(">I", raw[pos : pos+4])[0]; pos += 4
            cur = {"type": ht, "off": 0, "data": b"", "mem": sizes[ch] >> 30, "size": nl * 4, "rel": [], "rel_off": 0, "rel_sz": 0}
        elif ht == 0x3ec:
            ro = pos
            while True:
                c = struct.unpack(">I", raw[pos : pos+4])[0]; pos += 4
                if c == 0: break
                th = struct.unpack(">I", raw[pos : pos+4])[0]; pos += 4
                cur["rel"].append((th, struct.unpack(f">{c}I", raw[pos : pos + c*4])))
                pos += c * 4
            cur["rel_off"] = ro
            cur["rel_sz"] = pos - ro
        elif ht == 0x3f2:
            out.append(cur); ch += 1
        else:
            raise RuntimeError(f"Unknown hunk {hex(ht)} at {hex(pos)}")
    return out

def extract_and_scale(exe_path, src_w, src_h, dst_w=640, dst_h=480, anti_flicker=False):
    hs = parse_hunks(exe_path)
    h0 = hs[0]["data"]
    rel0 = sorted(o for th, offs in hs[0]["rel"] if th == 0 for o in offs)
    best, cur = [], []
    for o in rel0:
        cur = cur + [o] if cur and o == cur[-1] + 4 else [o]
        if len(cur) > len(best): best = cur
    ts = best[0]
    ptrs = [struct.unpack(">I", h0[o : o+4])[0] for o in best]
    uniq_ptrs = sorted(set(ptrs))

    # Znajdz okres audio z kodu
    pers = [struct.unpack(">H", h0[i+2:i+4])[0] for i in range(0, min(ts, len(h0)-6), 2)
            if h0[i:i+2] == b"\x3b\x7c" and h0[i+4:i+6] == b"\x00\xa6"]
    if not pers:
        pers = [struct.unpack(">H", h0[i+2:i+4])[0] for i in range(0, len(h0)-6, 2)
                if h0[i:i+2] == b"\x3b\x7c" and h0[i+4:i+6] == b"\x00\xa6"]
    per = pers[0] if pers else 293
    audio = hs[3]["data"]

    # Skalowanie X i Y do [8..dst_w-9] x [8..dst_h-9]
    mx = 4 if src_w <= 320 else 8
    my = 4 if src_h <= 256 else 8
    x_scale = float(dst_w - 16) / float(max(1, src_w - mx * 2))
    y_scale = float(dst_h - 16) / float(max(1, src_h - my * 2))
    frames_map = {}
    uniq_list = []
    uniq_idx = {}

    for p in uniq_ptrs:
        bg = struct.unpack(">H", h0[p : p+2])[0]
        cp = p + 2
        polys = []
        while cp + 4 <= len(h0):
            op, cnt = struct.unpack(">hH", h0[cp : cp+4])
            if op < 0: break
            if cp + 4 + cnt * 4 > len(h0): break
            raw_pts = struct.unpack(f">{cnt*2}h", h0[cp+4 : cp+4+cnt*4])
            pts = []
            for k in range(0, len(raw_pts), 2):
                x_in = raw_pts[k]
                y_in = raw_pts[k+1]
                x = int(round((x_in - mx) * x_scale + 8)) if src_w != dst_w else int(x_in)
                y = int(round((y_in - my) * y_scale + 8)) if src_h != dst_h else int(y_in)
                x = max(0, min(dst_w - 1, x))
                y = max(0, min(dst_h - 1, y))
                pt = (x, y)
                if not pts or pts[-1] != pt:
                    pts.append(pt)
            while len(pts) >= 3 and pts[0] == pts[-1]:
                pts.pop()
            if len(pts) >= 3:
                polys.append((op, tuple(pts)))
            cp += 4 + cnt * 4
        key = (bg, tuple(polys))
        if key not in uniq_idx:
            uniq_idx[key] = len(uniq_list)
            uniq_list.append(key)
        frames_map[p] = uniq_idx[key]

    seq = [frames_map[p] for p in ptrs]

    if anti_flicker and len(seq) > 4:
        for _ in range(2):
            for k in range(1, len(seq) - 1):
                if seq[k-1] == seq[k+1] and seq[k] != seq[k-1]:
                    seq[k] = seq[k-1]
            for k in range(1, len(seq) - 2):
                if seq[k-1] == seq[k+2] and seq[k] == seq[k+1] and seq[k] != seq[k-1]:
                    seq[k] = seq[k-1]
                    seq[k+1] = seq[k-1]

    return seq, uniq_list, per, audio

def write_scene_data(path, seq, uniq_list, per):
    hz = int(round(3546895.0 / per))
    lines = [
        f"AUDIO_PER equ {per}",
        f"AUDIO_HZ  equ {hz}",
        f"vec_frame_count: dc.w {len(seq)}",
        "        even",
        "vec_frame_table:",
    ]
    for idx in seq:
        lines.append(f"        dc.l vf_{idx}")
    for i, (bg, polys) in enumerate(uniq_list):
        lines.append(f"vf_{i}:  dc.w ${bg:04x}")
        for op, pts in polys:
            coords = ",".join(f"{x},{y}" for x, y in pts)
            lines.append(f"        dc.w {op},{len(pts)},{coords}")
        lines.append("        dc.w -1")
    open(path, "w").write("\n".join(lines) + "\n")

SLAVE_TMPL = """        machine 68020
        section code,code
ws:     moveq   #-1,d0
        rts
        dc.b    "WHDLOADS"
        dc.w    17,$0036
        dc.l    $00200000,0
        dc.w    _start-ws,0,0
        dc.b    0,$59
        dc.l    {EXPMEM}
        dc.w    _n-ws,_c-ws,_i-ws,0
        dc.l    0
        dc.w    0,0
_n:     dc.b    "{TITLE}",0
_c:     dc.b    "malek69 {CREDITS}",0
_i:     dc.b    "TRUE AGA 640x480 Non-Interlaced @ 50.02 Hz",10,"Clean Paula DMA Audio | Zero Interlace",10,"Press LMB / Fire / ESC to Exit",0
_e:     dc.b    "{EXE}",0
        even
rl:     dc.l    0
hb:     dcb.l   32,0
_start: lea     rl(pc),a1
        move.l  a0,(a1)
        move.l  a0,a2
        ; Minimalny stub ExecBase + graphics.library
        lea     $1000.w,a6
        move.l  a6,4.w
        move.w  #$0003,296(a6)
        lea     s_rts(pc),a0
        move.w  #$4ef9,-132(a6)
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
        move.w  #$4ef9,-228(a3)
        move.l  a0,-226(a3)
        move.w  #$4ef9,-888(a3)
        move.l  a0,-886(a3)
        move.w  #$4ef9,-270(a3)
        lea     s_tof(pc),a0
        move.l  a0,-268(a3)
        ; Wyzeruj Chip RAM bufory ($040000..$080000)
        lea     $00040000,a0
        move.l  #(262144/4)-1,d0
.cl_c:  clr.l   (a0)+
        subq.l  #1,d0
        bpl.s   .cl_c
        ; Rozmieszczenie hunków
        lea     ws(pc),a1
        move.l  $20(a1),d4              ; ExpMem base
        lea     hb(pc),a3
        move.l  d4,(a3)+                ; H0: code + scene_data
        move.l  #$00040000,(a3)+        ; H1: chip_cop (data_c)
        move.l  #$00041000,(a3)+        ; H2: chip_bpl (bss_c, 153600 B)
        move.l  d4,d0
        add.l   #{H3_ADDR},d0
        move.l  d0,(a3)+                ; H3: audio_fast (data_p)
        move.l  #$00068000,(a3)+        ; H4: audio_chip (bss_c, 16384 B)
        move.l  d4,d0
        add.l   #{H5_ADDR},d0
        move.l  d0,(a3)+                ; H5: vec_fast (bss_p, 639488 B)
        ; Zaladuj H0, H1, H3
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
        move.l  hb+12(pc),a1
        jsr     76(a2)
        ; Relokuj H0
        move.l  #{R0_SZ},d0
        move.l  #{R0_OFF},d1
        lea     _e(pc),a0
        lea     ws(pc),a1
        move.l  $20(a1),a1
        add.l   #{REL_TMP},a1
        jsr     76(a2)
        lea     ws(pc),a0
        move.l  $20(a0),a0
        add.l   #{REL_TMP},a0
        move.l  hb(pc),a1
        bsr.s   do_rel
        move.l  hb(pc),a0
        jsr     (a0)
        pea     0.w
        move.l  rl(pc),a0
        jmp     4(a0)
do_rel: lea     hb(pc),a3
.dr:    move.l  (a0)+,d7
        beq.s   .dn
        move.l  (a0)+,d0
        move.l  (a3,d0.w*4),d2
.rl:    move.l  (a0)+,d4
        add.l   d2,(a1,d4.l)
        subq.l  #1,d7
        bne.s   .rl
        bra.s   .dr
.dn:    rts
s_opn:  move.l  #$1400,d0
s_rts:  rts
s_tof:  move.l  $dff004,d0
        and.l   #$1ff00,d0
        cmp.l   #$12000,d0
        bne.s   s_tof
        rts
s_cop:  dc.l    $01000200,$fffffffe
        end
"""

def build_one(name, pkg_name, title, credits, src_exe, src_w, src_h, anti_flicker=False):
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"\n=== Budowanie {name} (640x480p @ 50.02 Hz) ===", flush=True)
    seq, uniq_list, per, audio = extract_and_scale(src_exe, src_w, src_h, 640, 480, anti_flicker=anti_flicker)
    print(f"  Klatki: {len(seq)} (unikalnych: {len(uniq_list)}), Audio: {len(audio)} B @ {3546895/per:.1f} Hz (PER={per})", flush=True)

    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(SRC_DIR):
            shutil.copy2(os.path.join(SRC_DIR, f), os.path.join(td, f))
        write_scene_data(os.path.join(td, "scene_data.i"), seq, uniq_list, per)
        open(os.path.join(td, "demo_audio.raw"), "wb").write(audio)

        exe_out = os.path.join(td, name)
        subprocess.run(
            ("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "main_640p.s", "-o", exe_out),
            cwd=td, check=True
        )
        os.chmod(exe_out, 0o755)
        hs = parse_hunks(exe_out)
        for i, h in enumerate(hs):
            print(f"  Hunk {i}: type={hex(h['type'])} mem={h['mem']} size={h['size']}B rel={h['rel_sz']}B", flush=True)

        # Adresy H3 i H5 w ExpMem (wyrownane do 16 B)
        h3_addr = (hs[0]["size"] + 4095) & ~4095
        h5_addr = (h3_addr + hs[3]["size"] + 4095) & ~4095
        rel_tmp = (h5_addr + hs[5]["size"] + 4095) & ~4095
        total_need = rel_tmp + hs[0]["rel_sz"] + 65536
        expmem = 0x00780000 if total_need <= 0x00780000 else ((total_need + 0x0fffff) & ~0x0fffff)
        print(f"  ExpMem potrzebny: {total_need/1024/1024:.2f} MB -> ws_ExpMem=${expmem:08x}", flush=True)

        # 1. Paczka FS-UAE (.zip z S/startup-sequence)
        fz = os.path.join(td, "fsuae")
        os.makedirs(os.path.join(fz, "S"), exist_ok=True)
        shutil.copy2(exe_out, os.path.join(fz, name))
        open(os.path.join(fz, "S", "startup-sequence"), "w").write(f"{name}\n")
        zip_path = os.path.join(OUT_DIR, f"{pkg_name}_640x480p50_FSUAE.zip")
        mk_zip(zip_path, fz)

        # 2. Paczka WHDLoad (.lha dla THEA1200 / Amiberry)
        slv_src = SLAVE_TMPL.format(
            EXPMEM=f"${expmem:08x}",
            TITLE=title, CREDITS=credits, EXE=name,
            H3_ADDR=f"${h3_addr:08x}", H5_ADDR=f"${h5_addr:08x}", REL_TMP=f"${rel_tmp:08x}",
            H0_SZ=hs[0]["size"], H0_OFF=hs[0]["off"],
            H1_SZ=hs[1]["size"], H1_OFF=hs[1]["off"],
            H3_SZ=hs[3]["size"], H3_OFF=hs[3]["off"],
            R0_SZ=hs[0]["rel_sz"], R0_OFF=hs[0]["rel_off"],
        )
        open(os.path.join(td, "slv.s"), "w").write(slv_src)
        pr = os.path.join(td, "lha_pkg")
        pd = os.path.join(pr, pkg_name)
        os.makedirs(pd, exist_ok=True)
        shutil.copy2(exe_out, os.path.join(pd, name))
        subprocess.run(
            ("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", os.path.join(pd, f"{pkg_name}.slave")),
            cwd=td, check=True
        )
        open(os.path.join(pr, f"{pkg_name}.info"), "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={pkg_name}.slave", "NoMMU")))
        open(os.path.join(pd, f"{pkg_name}.info"), "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={pkg_name}.slave", "NoMMU")))
        lha_path = os.path.join(OUT_DIR, f"{pkg_name}_640x480p50.lha")
        mk_lha(lha_path, pr)
        sha1 = hashlib.sha1(open(lha_path, "rb").read()).hexdigest()
        print(f"  OK LHA: {lha_path} ({os.path.getsize(lha_path)} B, sha1={sha1})", flush=True)
        print(f"  OK ZIP: {zip_path} ({os.path.getsize(zip_path)} B)", flush=True)
        return sha1, lha_path, zip_path

if __name__ == "__main__":
    targets = sys.argv[1:] if len(sys.argv) > 1 else ["badapple", "median", "intrinsic"]
    if "badapple" in targets:
        build_one(
            "BADAPPLE_A1200", "BadappleA1200_AGA",
            "Bad Apple!! AGA 640x480p50", "(ZUN / Anira | 2026)",
            os.path.join(SCRATCH, "ba512/BadappleA1200_AGA_060_HiRes512/BADAPPLE_A1200"),
            640, 512, anti_flicker=True
        )
    if "median" in targets:
        build_one(
            "MEDIAN_A1200", "MedianA1200_AGA",
            "Median AGA 640x480p50", "(Haujobb / 1998 | 2026)",
            os.path.join(SCRATCH, "md512/MedianA1200_AGA_060_HiRes512/MEDIAN_A1200"),
            640, 512, anti_flicker=False
        )
    if "intrinsic" in targets:
        build_one(
            "IntrinsicGravity", "Intrinsicgravity",
            "Intrinsic Gravity AGA 640x480p50", "(Still | 2026)",
            os.path.join(SCRATCH, "ig/Intrinsicgravity/IntrinsicGravity"),
            320, 256, anti_flicker=False
        )
