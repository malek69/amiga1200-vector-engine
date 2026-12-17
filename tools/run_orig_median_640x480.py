#!/usr/bin/env python3
import os, re, shutil, struct, subprocess, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_demo as bd, profile_patch as pp
from pack_640x480 import sync_xml

vid = os.path.expanduser("~/amiga1200-vector-engine/demos/median/hi.mp4")
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")
sd = "/tmp/_vec_median_orig640"
shutil.rmtree(sd, ignore_errors=True)
shutil.copytree(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src"), sd)

# 1. Oryginalny profil thea1200 (640x480 Non-Interlaced AGA, 12105 Hz, czysta glosnosc #28)
hz_t, vw, vh, ox, oy, vlim, sfx = pp.apply_profile(sd, "thea1200", 12105)
sx, sy = vw / 624.0, vh / 496.0
ap_txt = open(f"{sd}/audio_player.i").read().replace("#54", "#28")
open(f"{sd}/audio_player.i", "w").write(re.sub(r"#[0-9]+(?=,AUD[0-3]PER)", "#293", ap_txt))

# 2. Pelne 480 linii na ekranie 4:3 bez przeplotu i bez ucinania dolu (BPL1MOD = $0050)
gf = open(f"{sd}/gfx_engine.i").read().replace("dc.w    $0108,$0000\n    dc.w    $010a,$0000", "dc.w    $0108,$0050\n    dc.w    $010a,$0050").replace("dc.w    $0090,$2cc1", "dc.w    $0090,$1cc1")
open(f"{sd}/gfx_engine.i", "w").write(gf)

# 3. Generowanie audio + wektorow 640x480 dokladnie algorytmem z build_median.py
subprocess.run(("ffmpeg", "-y", "-v", "error", "-i", vid, "-vn", "-af", "highpass=f=45,lowpass=f=5500,alimiter=limit=0.85,aresample=12105:resampler=soxr,volume=0.75", "-f", "s8", "-ac", "1", "-ar", "12105", f"{sd}/median_audio.raw"), check=True)
proc = subprocess.Popen(("ffmpeg", "-v", "error", "-i", vid, "-vf", r"crop=min(iw\,ih*4/3):ih,scale=624:496:flags=lanczos,fps=50", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), stdout=subprocess.PIPE)
fb, uniq, fl, pr_raw, pr_lbl = 624 * 496 * 3, dict(), list(), None, None
k3 = np.ones((3, 3), dtype=np.uint8)
def snap_poly(pts, eps):
    ap_p = cv2.approxPolyDP(pts, eps, True).reshape(-1, 2)
    m = list()
    for x, y in ap_p:
        pt = (int(round(x * sx)) + ox, int(round(y * sy)) + oy)
        if not m or m[-1] != pt: m.append(pt)
    while len(m) >= 3 and next(iter(m)) == m[-1]: m.pop()
    # Usun zawrocenia kolinearne (A -> B -> A) po zaokragleniu do pikseli (zrodlo gliczy XOR)
    chg = True
    while chg and len(m) >= 3:
        chg = False
        for k in range(len(m)):
            p0, p1, p2 = m[(k - 1) % len(m)], m[k], m[(k + 1) % len(m)]
            if (p1[0] - p0[0]) * (p2[1] - p1[1]) == (p1[1] - p0[1]) * (p2[0] - p1[0]) and ((p1[0] - p0[0]) * (p2[0] - p1[0]) + (p1[1] - p0[1]) * (p2[1] - p1[1]) <= 0):
                m.pop(k); chg = True; break
    # Jesli po zaokragleniu niesasiednie krawedzie sie przecinaja, uprosc lekko (0 wyciekow XOR od 1. sekundy!)
    def _seg_x(a, b, c, d):
        def ccw(p1, p2, p3): return (p3[1]-p1[1])*(p2[0]-p1[0]) > (p2[1]-p1[1])*(p3[0]-p1[0])
        return ccw(a,c,d) != ccw(b,c,d) and ccw(a,b,c) != ccw(a,b,d)
    if len(m) >= 4 and eps < 5.5:
        n = len(m)
        for i in range(n):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1: continue
                if _seg_x(m[i], m[(i+1)%n], m[j], m[(j+1)%n]):
                    return snap_poly(pts, eps + 0.6)
    return tuple(m)
while True:
    raw = proc.stdout.read(fb)
    if len(raw) < fb: break
    if raw == pr_raw: fl.append(pr_lbl); continue
    rgb = np.frombuffer(raw, dtype=np.uint8).reshape((496, 624, 3))
    r, g, b = rgb[:, :, 0].astype(np.int16), rgb[:, :, 1].astype(np.int16), rgb[:, :, 2].astype(np.int16)
    k2 = np.ones((2, 2), dtype=np.uint8)
    red_m = cv2.morphologyEx(((r > 160) & (r - g > 90) & (r - b > 90)).astype(np.uint8), cv2.MORPH_OPEN, k2)
    gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
    blk_m = cv2.morphologyEx(((gray < 105) & (red_m == 0)).astype(np.uint8), cv2.MORPH_CLOSE, k2)
    dp = list()
    if np.any(blk_m):
        cnts, hr = cv2.findContours(blk_m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hr is not None:
            items = list()
            for i in range(len(cnts)):
                if cv2.contourArea(cnts[i]) < 18.0: continue
                d, par = 0, int(hr.item(0, i, 3))
                while par != -1: d += 1; par = int(hr.item(0, par, 3))
                items.append((d, i))
            items.sort()
            for eps in (2.0, 2.8, 3.6):
                dp, vt = list(), 0
                for d, i in items:
                    m = snap_poly(cnts[i], eps)
                    if len(m) >= 3: dp.append((d & 1, m)); vt += len(m)
                if vt <= 1200 or eps == 3.6: break
    if np.any(red_m):
        rcnts, rhr = cv2.findContours(red_m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if rhr is not None:
            for i in range(len(rcnts)):
                if cv2.contourArea(rcnts[i]) < 12.0: continue
                d, par = 0, int(rhr.item(0, i, 3))
                while par != -1: d += 1; par = int(rhr.item(0, par, 3))
                m = snap_poly(rcnts[i], 1.3)
                if len(m) >= 3: dp.append((3 if (d & 1) else 2, m))
    key = tuple(dp)
    if key not in uniq: uniq[key] = f"vf_{len(uniq)}"
    pr_raw, pr_lbl = raw, uniq[key]
    fl.append(pr_lbl)
proc.wait()

lines = list((f"vec_frame_count: dc.w {len(fl)}", "    even", "vec_frame_table:")) + list(f"    dc.l {l}" for l in fl)
for dp, l in uniq.items():
    lines.append(f"{l}: dc.w $0eee")
    for op, p in dp: lines.append(f"    dc.w {op},{len(p)}," + ",".join(f"{x},{y}" for x, y in p))
    lines.append("    dc.w -1")
open(f"{sd}/scene_data.i", "w").write(chr(10).join(lines) + chr(10))

# 4. Kompilacja + pakowanie z naszym czystym, bezkolizyjnym slave (audio w Chip RAM $00080000, 0 nakladania z ExpMem!)
from make_median_640x480 import SLAVE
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

print(f"Rozmiar Hunk 0 (klatki): {offs[0][1]} B | Hunk 3 (audio): {offs[3][1]} B")
pr = os.path.join(od, "_tmp_med_orig"); shutil.rmtree(pr, ignore_errors=True)
pd = os.path.join(pr, "MedianA1200_AGA"); os.makedirs(pd, exist_ok=True)
shutil.copy2(exe, f"{pd}/MEDIAN_A1200")
open(f"{sd}/slv.s", "w").write(SLAVE.format(H0_OFF=offs[0][0], H0_SZ=offs[0][1], H1_OFF=offs[1][0], H1_SZ=offs[1][1], H3_OFF=offs[3][0], H3_SZ=offs[3][1], R0_OFF=rels[0][0], R0_SZ=rels[0][1]))
subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{pd}/MedianA1200_AGA.slave"), cwd=sd, check=True)
open(f"{pr}/MedianA1200_AGA.info", "wb").write(bd.mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
open(f"{pd}/MedianA1200_AGA.info", "wb").write(bd.mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
usb = "/run/media/malek69/EBF6-F1CB"
moje = f"{usb}/moje dema"; os.makedirs(moje, exist_ok=True)
for dst in [f"{od}/MedianA1200_AGA_THEA1200.lha", f"{usb}/MedianA1200_AGA_THEA1200.lha", f"{moje}/MedianA1200_AGA_THEA1200.lha"]: bd.mk_lha(dst, pr)
shutil.rmtree(pr); shutil.rmtree(sd, ignore_errors=True)
sync_xml()
print("GOTOWE: Oryginalny Median 640x480 Non-Interlaced AGA!")
