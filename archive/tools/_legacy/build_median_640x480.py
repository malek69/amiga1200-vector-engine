#!/usr/bin/env python3
import os, re, shutil, subprocess, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_demo as bd, profile_patch as pp
from pack_640x480 import sync_xml

vid = os.path.expanduser("~/amiga1200-vector-engine/demos/median/hi.mp4")
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")
sd = "/tmp/_vec_median_640x480"
shutil.rmtree(sd, ignore_errors=True)
shutil.copytree(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src"), sd)

# 1. Pelna rozdzielczosc wektorow 640x480 (12105 Hz audio, glosnosc #28)
hz_t, vw, vh, ox, oy, vlim, sfx = pp.apply_profile(sd, "thea1200", 12105)
sx, sy = vw / 624.0, vh / 496.0
ap_txt = open(f"{sd}/audio_player.i").read().replace("#54", "#28")
open(f"{sd}/audio_player.i", "w").write(re.sub(r"#[0-9]+(?=,AUD[0-3]PER)", "#293", ap_txt))

# 2. Copperlista Non-Interlaced ($a200) z BPL1MOD=80 ($0050) -> wyswietla 100% z 480 linii od gory do dolu bez ucinania i bez przeplotu!
gf = open(f"{sd}/gfx_engine.i").read()
gf = gf.replace("dc.w    $0108,$0000\n    dc.w    $010a,$0000", "dc.w    $0108,$0050\n    dc.w    $010a,$0050")
open(f"{sd}/gfx_engine.i", "w").write(gf)

# 3. Audio + wektory 640x480 z hi.mp4 (czarne kontury + czerwone slonce)
subprocess.run(("ffmpeg", "-y", "-v", "error", "-i", vid, "-vn", "-af", "highpass=f=45,lowpass=f=5500,alimiter=limit=0.85,aresample=12105:resampler=soxr,volume=0.75", "-f", "s8", "-ac", "1", "-ar", "12105", f"{sd}/median_audio.raw"), check=True)
proc = subprocess.Popen(("ffmpeg", "-v", "error", "-i", vid, "-vf", r"crop=min(iw\,ih*4/3):ih,scale=624:496:flags=lanczos,fps=50", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), stdout=subprocess.PIPE)
fb, uniq, fl, pr_raw, pr_lbl = 624 * 496 * 3, dict(), list(), None, None
k3 = np.ones((3, 3), dtype=np.uint8)
def snap_poly(pts, eps):
    ap_p = cv2.approxPolyDP(pts, eps, True).reshape(-1, 2)
    m = list()
    for x, y in ap_p:
        pt = (int(round(x * sx)) + ox, (int(round(y * sy)) + oy) & ~1)
        if not m or m[-1] != pt: m.append(pt)
    while len(m) >= 3 and next(iter(m)) == m[-1]: m.pop()
    return tuple(m)
while True:
    raw = proc.stdout.read(fb)
    if len(raw) < fb: break
    if raw == pr_raw: fl.append(pr_lbl); continue
    rgb = np.frombuffer(raw, dtype=np.uint8).reshape((496, 624, 3))
    r, g, b = rgb[:, :, 0].astype(np.int16), rgb[:, :, 1].astype(np.int16), rgb[:, :, 2].astype(np.int16)
    red_m = cv2.morphologyEx(((r > 130) & (r - g > 55) & (r - b > 55)).astype(np.uint8), cv2.MORPH_CLOSE, k3)
    gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
    blk_m = ((gray < 115) & (red_m == 0)).astype(np.uint8)
    dp = list()
    if np.any(blk_m):
        cnts, hr = cv2.findContours(blk_m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hr is not None:
            items = list()
            for i in range(len(cnts)):
                if cv2.contourArea(cnts[i]) < 14.0: continue
                d, par = 0, int(hr.item(0, i, 3))
                while par != -1: d += 1; par = int(hr.item(0, par, 3))
                items.append((d, i))
            items.sort()
            for eps in (3.2, 4.2, 5.2):
                dp, vt = list(), 0
                for d, i in items:
                    m = snap_poly(cnts[i], eps)
                    if len(m) >= 3: dp.append((d & 1, m)); vt += len(m)
                if vt <= 1100 or eps == 5.2: break
    if np.any(red_m):
        rcnts, _ = cv2.findContours(red_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c in rcnts:
            if cv2.contourArea(c) < 20.0: continue
            (cx, cy), rad = cv2.minEnclosingCircle(c)
            cx_a, cy_a, rx_a, ry_a = cx * sx + ox, cy * sy + oy, rad * sx, rad * sy
            pts32 = list()
            for k in range(32):
                ang = (2.0 * np.pi * k) / 32.0
                pt = (max(0, min(639, int(round(cx_a + rx_a * np.cos(ang))))), max(0, min(479, int(round(cy_a + ry_a * np.sin(ang))))))
                if not pts32 or pts32[-1] != pt: pts32.append(pt)
            while len(pts32) >= 3 and next(iter(pts32)) == pts32[-1]: pts32.pop()
            if len(pts32) >= 3: dp.append((2, tuple(pts32)))
    key = tuple(dp)
    if key not in uniq: uniq[key] = f"vf_{len(uniq)}"
    pr_raw, pr_lbl = raw, uniq[key]
    fl.append(pr_lbl)
proc.wait()
if len(fl) > 4:
    for _ in range(2):
        for idx in range(1, len(fl) - 1):
            if fl[idx - 1] == fl[idx + 1] and fl[idx] != fl[idx - 1]: fl[idx] = fl[idx - 1]

lines = list((f"vec_frame_count: dc.w {len(fl)}", "    even", "vec_frame_table:")) + list(f"    dc.l {l}" for l in fl)
for dp, l in uniq.items():
    lines.append(f"{l}: dc.w $0eee")
    for op, p in dp: lines.append(f"    dc.w {op},{len(p)}," + ",".join(f"{x},{y}" for x, y in p))
    lines.append("    dc.w -1")
open(f"{sd}/scene_data.i", "w").write(chr(10).join(lines) + chr(10))

# 4. Kompilacja + pakowanie
from make_median_640x480 import SLAVE
import struct
exe = os.path.join(od, "MEDIAN_A1200")
subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "main.s", "-o", exe), cwd=sd, check=True)
raw = open(exe, "rb").read()
nh = struct.unpack(">I", raw[8:12])[0]; pos = 20 + nh * 4; offs, rels, ch = {}, {}, 0
while ch < nh and pos < len(raw):
    ht = struct.unpack(">I", raw[pos:pos+4])[0] & 0xffff; pos += 4
    if ht in (0x3e9, 0x3ea): sz = struct.unpack(">I", raw[pos:pos+4])[0] * 4; pos += 4; offs[ch] = (pos, sz); pos += sz
    elif ht == 0x3eb: pos += 4
    elif ht == 0x3ec:
        ro = pos
        while True:
            c = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4
            if c == 0: break
            pos += 4 + c * 4
        rels[ch] = (ro, pos - ro)
    elif ht == 0x3f2: ch += 1

pr = os.path.join(od, "_tmp_med_clean"); shutil.rmtree(pr, ignore_errors=True)
pd = os.path.join(pr, "MedianA1200_AGA"); os.makedirs(pd, exist_ok=True)
shutil.copy2(exe, f"{pd}/MEDIAN_A1200")
slv_clean = SLAVE.replace("        lea     $dff000,a5\n        move.w  #$0020,$1dc(a5)\n        move.w  #$0071,$1c0(a5)\n        move.w  #$020c,$1c8(a5)\n        move.w  #$0001,$1c6(a5)\n        move.w  #$001e,$1c4(a5)\n        move.w  #$0000,$1ce(a5)\n        move.w  #$0019,$1cc(a5)\n", "")
open(f"{sd}/slv.s", "w").write(slv_clean.format(H0_OFF=offs[0][0], H0_SZ=offs[0][1], H1_OFF=offs[1][0], H1_SZ=offs[1][1], H3_OFF=offs[3][0], H3_SZ=offs[3][1], R0_OFF=rels[0][0], R0_SZ=rels[0][1]))
subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{pd}/MedianA1200_AGA.slave"), cwd=sd, check=True)
open(f"{pr}/MedianA1200_AGA.info", "wb").write(bd.mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
open(f"{pd}/MedianA1200_AGA.info", "wb").write(bd.mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
usb = "/run/media/malek69/EBF6-F1CB"
for dst in [f"{od}/MedianA1200_AGA_THEA1200.lha", f"{usb}/MedianA1200_AGA_THEA1200.lha"]: bd.mk_lha(dst, pr)
shutil.rmtree(pr); shutil.rmtree(sd, ignore_errors=True)
sync_xml()
print("GOTOWE: Pelne Median 640x480 Non-Interlaced AGA (100% ekranu od gory do dolu + okragle slonca)!")
