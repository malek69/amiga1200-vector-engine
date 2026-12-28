#!/usr/bin/env python3
"""
vectorize_dynpal_640p.py - 4-kolorowy (2 bpl) wektoryzator 640x480 @ 50 FPS
z DYNAMICZNA paleta AGA Coppera (op = -2) per klatka/scena!

Format: V64Q (16B naglowek + 8B paleta startowa + bloki LZ4 64KB + delta V64C + op=-2).
"""
import os, struct, subprocess, sys
import cv2
import numpy as np

W, H = 640, 480
MX, MY = 2, 2
REPO = "/home/malek69/amiga1200-vector-engine"
STAGE = os.path.join(REPO, "releases", "v2.0.9_super_hdf", "_stage")
PREV_DIR = "/home/malek69/.gemini/antigravity/brain/d03549f9-e4ba-441e-b9c2-b2a9dd2143a1/scratch/dynpal_preview"

def rgb_to_aga12(r, g, b):
    return ((int(r) >> 4) << 8) | ((int(g) >> 4) << 4) | (int(b) >> 4)

def aga12_to_rgb(c):
    r = ((c >> 8) & 0xf) * 17
    g = ((c >> 4) & 0xf) * 17
    b = (c & 0xf) * 17
    return (r, g, b)

def pick_scene_pal_and_masks(bgr, mode):
    """
    Zwraca (pal4_rgb12, b1_mask, b2_mask) dopasowane do konkretnej klatki!
    pal4_rgb12: tuple 4 intow RGB12 (idx 0..3 = (bpl2, bpl1))
    """
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    if mode == "median":
        r, g, b = rgb[:,:,0].astype(np.int16), rgb[:,:,1].astype(np.int16), rgb[:,:,2].astype(np.int16)
        red_mask = (r - np.maximum(g, b)) > 48
        if int(np.count_nonzero(red_mask)) > 120:
            # Scena z czerwonym sloncem! 0=biel, 1=czern, 2=czerwien #f13, 3=szarosc
            pal = (rgb_to_aga12(244,244,244), rgb_to_aga12(17,17,17), rgb_to_aga12(244,24,56), rgb_to_aga12(136,136,136))
            q = np.zeros((H, W), dtype=np.uint8)
            q[gray <= 190] = 3
            q[gray <= 110] = 1
            q[red_mask] = 2
            return pal, (q & 1), ((q >> 1) & 1)
        else:
            # Klasyczne 4 poziomy szarosci op-art
            pal = (rgb_to_aga12(244,244,244), rgb_to_aga12(96,96,96), rgb_to_aga12(176,176,176), rgb_to_aga12(16,16,16))
            q = np.zeros((H, W), dtype=np.uint8)
            q[gray <= 212] = 2
            q[gray <= 142] = 1
            q[gray <= 68]  = 3
            return pal, (q & 1), ((q >> 1) & 1)

    elif mode in ("jaccuse", "eigenvectrex"):
        # Natywny Vectrex: czyste biale wektory na czerni + lekkie pogrubienie 2x2 dla 100% ostrosci!
        pal = (rgb_to_aga12(6, 8, 12), rgb_to_aga12(244, 248, 255), rgb_to_aga12(104, 216, 255), rgb_to_aga12(255, 255, 255))
        b1 = (gray > 48).astype(np.uint8)
        b1 = cv2.dilate(b1, np.ones((2, 2), dtype=np.uint8))
        b2 = (gray > 180).astype(np.uint8)
        return pal, b1, b2

    elif mode == "decade":
        # Atari ST Decade Demo Vector Screen: czysty bialy wireframe 3D bez ciezkiej szarej ramki!
        pal = (rgb_to_aga12(6, 6, 12), rgb_to_aga12(244, 248, 255), rgb_to_aga12(104, 216, 255), rgb_to_aga12(255, 255, 255))
        b1 = (gray > 170).astype(np.uint8)
        b1[:48, :] = 0
        b1[432:, :] = 0
        b1[:, :48] = 0
        b1[:, 592:] = 0
        b1 = cv2.dilate(b1, np.ones((2, 2), dtype=np.uint8))
        b2 = np.zeros((H, W), dtype=np.uint8)
        return pal, b1, b2

    elif mode == "monoamine":
        # 4 krystaliczne poziomy szarosci (Altair - Monoamine, 1. miejsce Demobit 2018!)
        pal = (rgb_to_aga12(12,12,14), rgb_to_aga12(88,88,92), rgb_to_aga12(170,170,174), rgb_to_aga12(242,242,244))
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        q = np.zeros((H, W), dtype=np.uint8)
        q[blur >= 48]  = 1
        q[blur >= 115] = 2
        q[blur >= 188] = 3
        return pal, (q & 1), ((q >> 1) & 1)

    elif mode == "intrinsic":
        # Sprawdz nasycenie klatki - czesc 1 (0-138s) ostra czarno-biala, czesc 2 (140-205s) MAX kolorowe!
        sm = cv2.resize(rgb, (80, 60))
        hsv = cv2.cvtColor(sm, cv2.COLOR_RGB2HSV)
        sat_frac = float(np.mean(hsv[:,:,1] > 50))
        if sat_frac < 0.04:
            # ZAWSZE spojna polaryzacja: c0=biel, c1=czern, b1=(gray<128) -> zero odwrocen!
            pal = (rgb_to_aga12(246,246,246), rgb_to_aga12(12,12,12), rgb_to_aga12(12,12,12), rgb_to_aga12(246,246,246))
            b1 = (gray < 128).astype(np.uint8)
            b2 = np.zeros((H, W), dtype=np.uint8)
            return pal, b1, b2
        # Kolorowa scena (140-205s): podbij nasycenie x1.5 zeby kolory byly MAX zywe!
        hsv_f = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv_f[:,:,1] = np.clip(hsv_f[:,:,1] * 1.55, 0, 255)
        hsv_f[:,:,2] = np.clip(hsv_f[:,:,2] * 1.08, 0, 255)
        rgb_vib = cv2.cvtColor(hsv_f.astype(np.uint8), cv2.COLOR_HSV2RGB)
        sm_vib = cv2.resize(rgb_vib, (80, 60))
        return kmeans4_vivid_pal_masks(rgb_vib, sm_vib)

    else:
        # chaos & fermi: dynamiczne 4 kolory z klatki (k-means na zmniejszonej klatce)
        sm = cv2.resize(rgb, (80, 60))
        return kmeans4_pal_masks(rgb, sm)

def kmeans4_vivid_pal_masks(rgb, sm):
    """Wybiera tlo + 3 NAJBARDZIEJ NASYCONE, rozne kolory (koniec z szara tecza!)."""
    data = sm.reshape(-1, 3).astype(np.float32)
    hsv = cv2.cvtColor(sm, cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(np.float32)
    sat = hsv[:, 1]
    val = hsv[:, 2]

    # 1. Tlo: mediana najczestszego skraju (ciemne albo jasne)
    if float(np.mean(val < 40)) >= 0.25:
        bg = np.array([8.0, 8.0, 12.0], dtype=np.float32)
    elif float(np.mean(val > 215)) >= 0.25:
        bg = np.array([248.0, 248.0, 248.0], dtype=np.float32)
    else:
        bg = np.median(data, axis=0)

    # 2. Wybierz 3 najbardziej nasycone i oddalone od siebie kolory (farthest-point!)
    vivid_idx = np.where((sat > 70) & (val > 50))[0]
    chosen = [bg]
    if len(vivid_idx) >= 3:
        pool = data[vivid_idx]
        # Start od najbardziej nasyconego piksela
        best_s = np.argmax(sat[vivid_idx] * val[vivid_idx])
        chosen.append(pool[best_s])
        while len(chosen) < 4:
            # Najdalszy od juz wybranych kolorow (wazony nasyceniem)
            c_arr = np.array(chosen, dtype=np.float32)
            dists = np.min(np.sum((pool[:, None, :] - c_arr[None, :, :]) ** 2, axis=2), axis=1)
            score = dists * (0.5 + sat[vivid_idx] / 255.0)
            chosen.append(pool[int(np.argmax(score))])
    while len(chosen) < 4:
        chosen.append(np.array([240.0, 240.0, 240.0], dtype=np.float32))

    centers = np.array(chosen[:4], dtype=np.float32)
    # 2 lekkie iteracje zeby dopasowac, ale zachowac zywe kolory
    for _ in range(2):
        d = np.sum((data[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        lbl = np.argmin(d, axis=1)
        for k in range(1, 4):
            sel = data[lbl == k]
            if len(sel) >= 12:
                centers[k] = 0.55 * sel.mean(axis=0) + 0.45 * centers[k]

    clum = 0.299*centers[:,0] + 0.587*centers[:,1] + 0.114*centers[:,2]
    srt = np.argsort(clum)
    centers = centers[srt]
    pal12 = tuple(rgb_to_aga12(c[0], c[1], c[2]) for c in centers)
    pal_rgb = np.array([aga12_to_rgb(c) for c in pal12], dtype=np.float32)
    small_q = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    px = small_q.reshape(-1, 3)
    d = np.sum((px[:, None, :] - pal_rgb[None, :, :]) ** 2, axis=2)
    q = np.argmin(d, axis=1).astype(np.uint8).reshape((H // 2, W // 2))
    q_full = cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)
    return pal12, (q_full & 1), ((q_full >> 1) & 1)

def kmeans4_pal_masks(rgb, sm):
    """Wyznacza 4 reprezentatywne kolory (RGB12) posortowane po jasnosci i mapuje klatke."""
    data = sm.reshape(-1, 3).astype(np.float32)
    # Deterministyczna inicjalizacja K=4 po percentylach jasnosci -> zero migania kolorow!
    lum = 0.299*data[:,0] + 0.587*data[:,1] + 0.114*data[:,2]
    order = np.argsort(lum)
    n = len(data)
    centers = np.array([
        data[order[int(n * 0.10)]],
        data[order[int(n * 0.45)]],
        data[order[int(n * 0.78)]],
        data[order[int(n * 0.96)]],
    ], dtype=np.float32)
    # 4 szybkie iteracje Lloyd k-means (wystarcza i jest super szybkie!)
    for _ in range(4):
        d = np.sum((data[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        lbl = np.argmin(d, axis=1)
        for k in range(4):
            sel = data[lbl == k]
            if len(sel) >= 8:
                centers[k] = sel.mean(axis=0)
    clum = 0.299*centers[:,0] + 0.587*centers[:,1] + 0.114*centers[:,2]
    srt = np.argsort(clum)
    centers = centers[srt]
    # Ogranicz do 12-bit AGA
    pal12 = tuple(rgb_to_aga12(c[0], c[1], c[2]) for c in centers)
    pal_rgb = np.array([aga12_to_rgb(c) for c in pal12], dtype=np.float32)
    # Mapuj pelna klatke 640x480 w blokach (niskie zuzycie RAM)
    small_q = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    px = small_q.reshape(-1, 3)
    d = np.sum((px[:, None, :] - pal_rgb[None, :, :]) ** 2, axis=2)
    q = np.argmin(d, axis=1).astype(np.uint8).reshape((H // 2, W // 2))
    q_full = cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)
    return pal12, (q_full & 1), ((q_full >> 1) & 1)

def mask_to_polys(mask, op_base, eps, min_area, vlim):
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

def encode_polys_delta(polys, pal12=None):
    buf = bytearray()
    if pal12 is not None:
        buf += struct.pack(">hHHHH", -2, *pal12)
    for op, pts in polys:
        buf += struct.pack(">hH", op, len(pts))
        if not pts:
            continue
        px, py = pts[0]
        buf += struct.pack(">hh", px, py)
        for x, y in pts[1:]:
            dx, dy = x - px, y - py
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
    lz_frame = subprocess.check_output(["lz4", "-9", "-B4", "-c"], input=chunk, stderr=subprocess.DEVNULL)
    assert lz_frame[:4] == b"\x04\x22\x4d\x18"
    flg = lz_frame[4]
    pos = 6 + (8 if (flg & 0x08) else 0) + 1
    bsz = struct.unpack("<I", lz_frame[pos:pos+4])[0]; pos += 4
    return bool(bsz & 0x80000000), lz_frame[pos:pos+(bsz & 0x7fffffff)]

CONFIGS = {
    "median":     {"video": f"{REPO}/demos/median/hi.mp4",               "pad": "white", "eps": 0.9,  "vlim": 1600, "min_a": 12.0},
    "malewitsch": {"video": f"{REPO}/demos/malewitsch/malewitsch.mp4",   "pad": "black", "eps": 0.9,  "vlim": 2000, "min_a": 8.0},
    "jaccuse":      {"video": f"{REPO}/demos/jaccuse/jaccuse.mp4",           "pad": "black", "eps": 0.9,  "vlim": 1600, "min_a": 4.0},
    "eigenvectrex": {"video": f"{REPO}/demos/eigenvectrex/eigenvectrex.mp4", "pad": "black", "eps": 0.9,  "vlim": 1600, "min_a": 4.0},
    "decade":       {"video": f"{REPO}/demos/decade/decade.mp4",             "pad": "black", "eps": 0.95, "vlim": 1700, "min_a": 5.0},
    "hero":       {"video": f"{REPO}/demos/hero/hero_cut.mp4",           "pad": "black", "eps": 0.9,  "vlim": 1600, "min_a": 9.0},
    "monoamine":  {"video": f"{REPO}/demos/monoamine/monoamine.mp4",     "pad": "black", "eps": 1.0,  "vlim": 1900, "min_a": 10.0},
    "intrinsic": {"video": f"{REPO}/demos/intrinsic/intrinsic.mp4", "pad": "black", "eps": 0.65, "vlim": 3200, "min_a": 3.0},
    "chaos":     {"video": f"{REPO}/demos/chaostheory/chaos.mp4",   "pad": "black", "eps": 1.15, "vlim": 1500, "min_a": 12.0},
    "fermi":     {"video": f"{REPO}/demos/fermiparadox/fermi.mp4",  "pad": "black", "eps": 1.15, "vlim": 1500, "min_a": 12.0},
}

def render_previews():
    os.makedirs(PREV_DIR, exist_ok=True)
    tests = [
        ("median",    28,  "median_28s_gray"),
        ("median",    102, "median_102s_redsun"),
        ("intrinsic", 65,  "ig_65s_bw"),
        ("intrinsic", 165, "ig_165s_rainbow"),
        ("intrinsic", 190, "ig_190s_nvscene"),
        ("chaos",     102, "chaos_102s_gold"),
        ("chaos",     165, "chaos_165s_blue"),
        ("fermi",     242, "fermi_242s_eclipse"),
        ("fermi",     264, "fermi_264s_red"),
    ]
    tiles = []
    for mode, sec, lbl in tests:
        cfg = CONFIGS[mode]
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", str(sec), "-i", cfg["video"], "-frames:v", "1",
            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:{cfg['pad']}",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
        ])
        bgr = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3))
        pal12, m1, m2 = pick_scene_pal_and_masks(bgr, mode)
        p1, _ = mask_to_polys(m1, 0, cfg["eps"], cfg["min_a"], cfg["vlim"] // 2 + 150)
        p2, _ = mask_to_polys(m2, 2, cfg["eps"], cfg["min_a"], cfg["vlim"] // 2 + 150)
        r1 = np.zeros((H, W), dtype=np.uint8)
        r2 = np.zeros((H, W), dtype=np.uint8)
        for _, pts in p1:
            t = np.zeros((H, W), dtype=np.uint8)
            cv2.fillPoly(t, [np.array(pts, dtype=np.int32)], 1); r1 ^= t
        for _, pts in p2:
            t = np.zeros((H, W), dtype=np.uint8)
            cv2.fillPoly(t, [np.array(pts, dtype=np.int32)], 1); r2 ^= t
        pal_arr = np.array([aga12_to_rgb(c) for c in pal12], dtype=np.uint8)
        out = cv2.cvtColor(pal_arr[(r2 << 1) | r1], cv2.COLOR_RGB2BGR)
        sm = cv2.resize(out, (320, 240))
        cv2.putText(sm, lbl, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
        tiles.append(sm)
    grid = np.vstack([np.hstack(tiles[i:i+3]) for i in range(0, 9, 3)])
    gp = os.path.join(PREV_DIR, "dynpal_grid.png")
    cv2.imwrite(gp, grid)
    print("OK PREVIEW:", gp)

def encode_demo(name, fps=50, audio_hz=14075):
    cfg = CONFIGS[name]
    out_v64 = os.path.join(STAGE, f"{name}.v64")
    vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:{cfg['pad']},fps={fps}"
    print(f"[{name}] Dynamiczna paleta 4-kol. V64Q -> {out_v64}", flush=True)
    proc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", cfg["video"],
        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
    ], stdout=subprocess.PIPE)

    fb = W * H * 3
    payload = bytearray()
    prev_raw = None
    prev_enc = None
    cur_pal = None
    init_pal = None
    n_fr = 0
    uniq = 0
    pal_changes = 0

    min_a = cfg["min_a"]
    # Adaptacyjny VFR (Variable Frame Rate wedlug ruchu!):
    # - statyczne / prawie nieruchome klatki -> frame_len = 0 (2 bajty!)
    # - duzy ruch -> pelne 50 FPS!
    last_m1 = None
    last_m2 = None
    skip_run = 0
    vfr_skips = 0
    motion_thr = 0.0028 if name == "intrinsic" else 0.0040

    while True:
        raw = proc.stdout.read(fb)
        if len(raw) < fb:
            break
        n_fr += 1
        if prev_raw is not None and raw == prev_raw:
            payload += struct.pack(">H", 0)
            vfr_skips += 1
            continue
        prev_raw = raw
        bgr = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3))
        pal12, m1, m2 = pick_scene_pal_and_masks(bgr, name)
        if init_pal is None:
            init_pal = pal12
            cur_pal = pal12
        send_pal = None
        if pal12 != cur_pal:
            diff = sum(abs(((a>>8)&0xf)-((b>>8)&0xf)) + abs(((a>>4)&0xf)-((b>>4)&0xf)) + abs((a&0xf)-(b&0xf)) for a, b in zip(pal12, cur_pal))
            if mode_strict(name) or diff >= 6:
                cur_pal = pal12
                send_pal = pal12
                pal_changes += 1
            else:
                pal12 = cur_pal

        # VFR: pomin klatke jesli ruch < motion_thr (max 8 pominietych z rzedu)
        if send_pal is None and last_m1 is not None and skip_run < 8:
            chg = int(np.count_nonzero((m1 ^ last_m1) | (m2 ^ last_m2)))
            if (chg / float(W * H)) < motion_thr:
                payload += struct.pack(">H", 0)
                skip_run += 1
                vfr_skips += 1
                continue

        last_m1 = m1
        last_m2 = m2
        skip_run = 0

        # Dynamiczne usuwanie mikro-robaczkow na pustym tle (0-10s) oraz
        # odchudzenie 3 kropkowo-poltonowych scen (30-45s, 105-135s), ktore
        # zajmowaly 53% pliku intrinsic.v64 (~8.9 MB z 16.7 MB)!
        cur_min_a = min_a
        cur_eps = cfg["eps"]
        cur_vlim = cfg["vlim"] // 2 + 150
        if name == "intrinsic":
            if (1500 <= n_fr <= 2250) or (5250 <= n_fr <= 6750):
                cur_min_a = 18.0
                cur_eps = 1.45
                cur_vlim = 650
            elif send_pal is None and int(np.count_nonzero(m2)) == 0:
                cov = float(np.count_nonzero(m1)) / float(W * H)
                if cov < 0.015 or cov > 0.985:
                    cur_min_a = 20.0

        p1, _ = mask_to_polys(m1, 0, cur_eps, cur_min_a, cur_vlim)
        p2, _ = mask_to_polys(m2, 2, cur_eps, cur_min_a, cur_vlim)
        enc = encode_polys_delta(p1 + p2, send_pal)
        if len(enc) > 65530:
            enc = struct.pack(">h", -1)
        if send_pal is None and prev_enc is not None and enc == prev_enc:
            payload += struct.pack(">H", 0)
            vfr_skips += 1
            continue
        prev_enc = enc
        uniq += 1
        payload += struct.pack(">H", len(enc)) + enc
        if n_fr % 2500 == 0:
            print(f"    [{name}] {n_fr} kl. (uniq={uniq}, vfr_skip={vfr_skips}, pal_chg={pal_changes}, raw={len(payload)/1024/1024:.2f} MB)...", flush=True)
    proc.wait()

    if init_pal is None:
        init_pal = (0x000, 0x555, 0xaaa, 0xfff)
    out = bytearray(struct.pack(">4sIII", b"V64Q", n_fr, audio_hz, len(payload)))
    out += struct.pack(">HHHH", *init_pal)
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
    print(f"    DONE [{name}]: {n_fr} kl., uniq={uniq}, vfr_skip={vfr_skips}, pal_chg={pal_changes}, raw={len(payload)/1024/1024:.2f} MB -> V64Q={len(out)/1024/1024:.2f} MB", flush=True)

def mode_strict(name):
    return name == "median"

if __name__ == "__main__":
    if "--preview" in sys.argv:
        render_previews()
    elif "--only" in sys.argv:
        idx = sys.argv.index("--only")
        for nm in sys.argv[idx + 1].split(","):
            encode_demo(nm.strip())
