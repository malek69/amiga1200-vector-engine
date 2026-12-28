#!/usr/bin/env python3
"""
vectorize_4col_640p.py - 2-bitplanowy (4-kolorowy!) wektoryzator 640x480 @ 50 FPS
dla STREAM_PLAY (V64L + 4-kolorowa paleta AGA 12-bit w naglowku!).

Tryby:
  --preview  : renderuje 1 klatke kazdego dema do scratch/vec_preview/ i konczy
  --all      : generuje pelne pliki .v64 (V64L z flaga palety!) do releases/v2.0.9_super_hdf/_stage/
"""
import argparse, os, struct, subprocess, sys
import cv2
import numpy as np

W, H = 640, 480
MX, MY = 2, 2
REPO = "/home/malek69/amiga1200-vector-engine"
STAGE = os.path.join(REPO, "releases", "v2.0.9_super_hdf", "_stage")
PREV_DIR = "/home/malek69/.gemini/antigravity/brain/d03549f9-e4ba-441e-b9c2-b2a9dd2143a1/scratch/vec_preview"

def rgb_to_aga12(r, g, b):
    return ((r >> 4) << 8) | ((g >> 4) << 4) | (b >> 4)

# Konfiguracja kazdego dema: paleta 4 kolorow (idx 0..3 = bpl2:bpl1)
# idx 0 = (0,0), idx 1 = (0,1), idx 2 = (1,0), idx 3 = (1,1)
DEMOS = {
    "badapple": {
        "video": f"{REPO}/demos/badapple/badapple.mp4",
        "pal": [(238,238,238), (17,17,17), (224,32,48), (17,17,17)],
        "pad": "white",
        "eps": 1.0,
        "vlim": 1600,
        "prev_sec": 42,
    },
    "median": {
        "video": f"{REPO}/demos/median/hi.mp4",
        "pal": [(240,240,240), (96,96,96), (176,176,176), (16,16,16)],
        "pad": "white",
        "eps": 0.9,
        "vlim": 1600,
        "prev_sec": 28,
    },
    "intrinsic": {
        "video": f"{REPO}/demos/intrinsic/intrinsic.mp4",
        "pal": [(240,240,240), (20,24,36), (56,128,224), (16,16,24)],
        "pad": "auto",
        "eps": 1.0,
        "vlim": 1800,
        "prev_sec": 65,
    },
    "cdak": {
        "video": f"{REPO}/demos/cdak/cdak.mp4",
        "pal": [(4,8,20), (18,76,156), (48,188,248), (238,250,255)],
        "pad": "black",
        "eps": 1.15,
        "vlim": 1600,
        "prev_sec": 60,
    },
    "chaos": {
        "video": f"{REPO}/demos/chaostheory/chaos.mp4",
        "pal": [(4,6,14), (36,78,128), (104,186,248), (242,248,255)],
        "pad": "black",
        "eps": 1.1,
        "vlim": 1500,
        "prev_sec": 75,
    },
    "fermi": {
        "video": f"{REPO}/demos/fermiparadox/fermi.mp4",
        "pal": [(4,6,14), (24,104,156), (220,160,56), (255,240,200)],
        "pad": "black",
        "eps": 1.15,
        "vlim": 1500,
        "prev_sec": 90,
    },
}

def make_masks(bgr, mode):
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    if mode == "badapple":
        b1 = (cv2.medianBlur(gray, 3) < 128).astype(np.uint8)
        b2 = np.zeros((H, W), dtype=np.uint8)
        return b1, b2
    elif mode == "median":
        q = np.zeros((H, W), dtype=np.uint8)
        q[gray <= 212] = 2  # jasnoszary
        q[gray <= 142] = 1  # ciemnoszary
        q[gray <= 68]  = 3  # czarny
        return (q & 1), ((q >> 1) & 1)
    elif mode == "intrinsic":
        if np.mean(gray) > 127:
            b1 = (gray < 145).astype(np.uint8)
        else:
            b1 = (gray > 95).astype(np.uint8)
        # Subtelny blekitny obrys na 2. bitplanie
        b2 = cv2.dilate(b1, np.ones((3, 3), dtype=np.uint8)) ^ b1
        return b1, b2
    elif mode == "cdak":
        # 4 prawdziwe pasma jasnosci: <35 -> 0, 35..85 -> 1 (granat), 85..160 -> 2 (cyjan), >160 -> 3 (biel)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        q = np.zeros((H, W), dtype=np.uint8)
        q[blur >= 35]  = 1
        q[blur >= 85]  = 2
        q[blur >= 165] = 3
        return (q & 1), ((q >> 1) & 1)
    elif mode == "chaos":
        # Wyzsze progi + lekkie otwarcie: ostre czasteczki, zero rozlanej plamy
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        q = np.zeros((H, W), dtype=np.uint8)
        q[blur >= 52]  = 1
        q[blur >= 105] = 2
        q[blur >= 170] = 3
        return (q & 1), ((q >> 1) & 1)
    elif mode == "fermi":
        # Ocean (1), zloty lad / chmury (2), jasna flara (3)
        b, g, r = bgr[:,:,0].astype(np.int16), bgr[:,:,1].astype(np.int16), bgr[:,:,2].astype(np.int16)
        lum = gray
        q = np.zeros((H, W), dtype=np.uint8)
        q[lum >= 32] = 1
        q[(lum >= 78) | ((r - b > 22) & (lum >= 38))] = 2
        q[lum >= 168] = 3
        return (q & 1), ((q >> 1) & 1)

def mask_to_polys(mask, op_base, eps, min_area, vlim):
    """Konwertuje maske binarna 0/1 na liste wielokatow (op, pts) z sortowaniem depth (op=base+0/1)."""
    if not np.any(mask):
        return [], 0
    cnts, hr = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hr is None:
        return [], 0
    items = []
    for i in range(len(cnts)):
        area = cv2.contourArea(cnts[i])
        if area < min_area:
            continue
        d, par = 0, int(hr[0, i, 3])
        while par != -1:
            d += 1
            par = int(hr[0, par, 3])
        items.append((d, area, i))
    items.sort(key=lambda t: (t[0], -t[1]))

    # Adaptacyjny eps jesli przekracza limit wierzcholkow
    for e_mul in (1.0, 1.4, 2.0, 2.8, 4.0):
        cur_eps = eps * e_mul
        polys = []
        vt = 0
        for d, area, i in items:
            if area < (min_area * 1.4 if (d & 1) else min_area):
                continue
            pts = cv2.approxPolyDP(cnts[i], cur_eps, True).reshape(-1, 2)
            m = []
            for x, y in pts:
                px = max(MX, min(W - 1 - MX, int(x)))
                py = max(MY, min(H - 1 - MY, int(y)))
                pt = (px, py)
                if not m or m[-1] != pt:
                    m.append(pt)
            while len(m) >= 3 and m[0] == m[-1]:
                m.pop()
            if len(m) >= 3:
                polys.append((op_base + (d & 1), m))
                vt += len(m)
        if vt <= vlim:
            return polys, vt
    return polys, vt

def encode_polys(polys):
    buf = bytearray()
    for op, pts in polys:
        buf += struct.pack(">hH", op, len(pts))
        for x, y in pts:
            buf += struct.pack(">hh", x, y)
    buf += struct.pack(">h", -1)
    return bytes(buf)

def render_preview():
    os.makedirs(PREV_DIR, exist_ok=True)
    for name, cfg in DEMOS.items():
        pad_col = "white" if cfg["pad"] == "white" else "black"
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", str(cfg["prev_sec"]), "-i", cfg["video"],
            "-frames:v", "1",
            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:{pad_col}",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
        ])
        bgr = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3))
        m1, m2 = make_masks(bgr, name)
        min_a = 8.0 if name in ("cdak", "chaos") else 10.0
        p1, v1 = mask_to_polys(m1, 0, cfg["eps"], min_a, cfg["vlim"] // 2 + 200)
        p2, v2 = mask_to_polys(m2, 2, cfg["eps"], min_a, cfg["vlim"] // 2 + 200)
        r1 = np.zeros((H, W), dtype=np.uint8)
        r2 = np.zeros((H, W), dtype=np.uint8)
        for op, pts in p1:
            t = np.zeros((H, W), dtype=np.uint8)
            cv2.fillPoly(t, [np.array(pts, dtype=np.int32)], 1)
            r1 ^= t
        for op, pts in p2:
            t = np.zeros((H, W), dtype=np.uint8)
            cv2.fillPoly(t, [np.array(pts, dtype=np.int32)], 1)
            r2 ^= t
        idx = (r2 << 1) | r1
        pal = np.array(cfg["pal"], dtype=np.uint8)
        out = cv2.cvtColor(pal[idx], cv2.COLOR_RGB2BGR)
        p = os.path.join(PREV_DIR, f"{name}_v2.png")
        cv2.imwrite(p, out)
        print(f"PREVIEW {name:10s}: bpl1={v1:4d} vtx ({len(p1):3d}p), bpl2={v2:4d} vtx ({len(p2):3d}p) -> {p}")

def encode_polys_delta(polys):
    """Koduje liste (op, pts) jako bezstratny strumien V64C (parzysta dlugosc!)."""
    buf = bytearray()
    for op, pts in polys:
        buf += struct.pack(">hH", op, len(pts))
        if not pts:
            continue
        px, py = pts[0]
        buf += struct.pack(">hh", px, py)
        for x, y in pts[1:]:
            dx = x - px
            dy = y - py
            if -127 <= dx <= 127 and -128 <= dy <= 127:
                buf += struct.pack(">bb", dx, dy)
            else:
                buf += struct.pack(">bhh", -128, x, y)
            px, py = x, y
    buf += struct.pack(">h", -1)
    if len(buf) & 1:
        buf.append(0)
    return bytes(buf)

def extract_lz4_block(chunk):
    lz_frame = subprocess.check_output(["lz4", "-9", "-B4", "-c"], input=chunk)
    assert lz_frame[:4] == b"\x04\x22\x4d\x18"
    flg = lz_frame[4]
    pos = 6 + (8 if (flg & 0x08) else 0) + 1
    bsz = struct.unpack("<I", lz_frame[pos:pos+4])[0]; pos += 4
    is_raw = bool(bsz & 0x80000000)
    sz = bsz & 0x7fffffff
    return is_raw, lz_frame[pos:pos+sz]

def encode_demo(name, fps=50, audio_hz=14075):
    cfg = DEMOS[name]
    out_v64 = os.path.join(STAGE, f"{name}.v64")
    pad_col = "white" if cfg["pad"] == "white" else "black"
    vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:{pad_col},fps={fps}"
    print(f"[{name}] Wektoryzacja 4-kol. 640x480@{fps} -> {out_v64}", flush=True)
    proc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", cfg["video"],
        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
    ], stdout=subprocess.PIPE)

    fb = W * H * 3
    payload = bytearray()
    prev_raw = None
    prev_enc = None
    n_fr = 0
    uniq = 0
    min_a = 10.0 if name in ("cdak", "chaos") else 12.0

    while True:
        raw = proc.stdout.read(fb)
        if len(raw) < fb:
            break
        n_fr += 1
        if prev_raw is not None and raw == prev_raw:
            payload += struct.pack(">H", 0)
            continue
        prev_raw = raw
        bgr = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3))
        m1, m2 = make_masks(bgr, name)
        p1, _ = mask_to_polys(m1, 0, cfg["eps"], min_a, cfg["vlim"] // 2 + 150)
        p2, _ = mask_to_polys(m2, 2, cfg["eps"], min_a, cfg["vlim"] // 2 + 150)
        enc = encode_polys_delta(p1 + p2)
        if len(enc) > 65530:
            enc = struct.pack(">h", -1)
        if prev_enc is not None and enc == prev_enc:
            payload += struct.pack(">H", 0)
            continue
        prev_enc = enc
        uniq += 1
        payload += struct.pack(">H", len(enc)) + enc
        if n_fr % 2000 == 0:
            print(f"    [{name}] {n_fr} klatek (uniq={uniq}, raw={len(payload)/1024/1024:.2f} MB)...", flush=True)
    proc.wait()

    # Zapis V64Q (16B hdr + 8B paleta RGB12 + bloki LZ4 64KB)
    pal12 = [rgb_to_aga12(r, g, b) for (r, g, b) in cfg["pal"]]
    out = bytearray(struct.pack(">4sIII", b"V64Q", n_fr, audio_hz, len(payload)))
    out += struct.pack(">HHHH", *pal12)
    pos = 0
    while pos < len(payload):
        chunk = bytes(payload[pos:pos+65536])
        pos += len(chunk)
        is_raw, bdata = extract_lz4_block(chunk)
        if is_raw or len(bdata) >= len(chunk):
            out += struct.pack(">II", 0x80000000 | len(chunk), len(chunk)) + chunk
        else:
            out += struct.pack(">II", len(bdata), len(chunk)) + bdata
    out += struct.pack(">II", 0, 0)
    with open(out_v64, "wb") as f:
        f.write(out)
    print(f"    DONE [{name}]: {n_fr} kl. (uniq={uniq}), raw={len(payload)/1024/1024:.2f} MB -> V64Q={len(out)/1024/1024:.2f} MB", flush=True)

if __name__ == "__main__":
    if "--preview" in sys.argv:
        render_preview()
    elif "--all" in sys.argv:
        for name in ("badapple", "median", "intrinsic", "cdak", "chaos", "fermi"):
            encode_demo(name)
    elif "--only" in sys.argv:
        idx = sys.argv.index("--only")
        for name in sys.argv[idx + 1].split(","):
            encode_demo(name.strip())
