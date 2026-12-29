#!/usr/bin/env python3
"""
Hybrydowy koder HERO -> UMFL (640x480 @ 25 FPS) laczacy wszystkie warstwy AGA
jednocześnie w kazdej klatce:
  - Raster 16x16 (AXV_PLANE op=3: SKIP / FILL / RAW / XOR_REF) na 2 bitplanach
    z ostra czarna kreska (adaptiveThreshold) i lekkim Bayer 4x4 ditheringiem
  - Copper gradient COLOR0 (UMF_GRAD60 op=12: 60 pasow RGB12 = 120 B/kl.)
  - 24-bit paleta AGA (UMF_PAL24 op=15: 4 kolory RGB24 = 12 B)
  - Sprzetowy sprite SPR0 (UMF_SPR0_POS op=13 + UMF_SPR0_DATA op=14: 16x16 + 3 kol.)
  - Blokowa kompresja LZ4 (kontener 'UMFL', flags=0x18: 25 FPS + Copper gradient)
"""
import os
import struct
import sys
import cv2
import numpy as np

W, H = 640, 480
BW, BH = W // 16, H // 16  # 40 x 30 = 1200 blokow 16x16
BPL_STRIDE = W // 8        # 80 B / linie
BPL_SZ = BPL_STRIDE * H    # 38400 B

# Macierz Bayer 4x4 (0..15) znormalizowana do [-0.5, +0.5]
BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
], dtype=np.float32) / 16.0) - 0.5


def lz4_block_compress(data: bytes) -> bytes:
    """Prosty kompresor LZ4 zgodny z lz4_decompress w uni_player.s."""
    try:
        import lz4.block
        return lz4.block.compress(data, store_size=False)
    except ImportError:
        pass
    # Fallback Pythonowy (wolniejszy, ale zawsze dziala)
    n = len(data)
    out = bytearray()
    anchor = 0
    pos = 0
    ht = {}
    while pos + 4 <= n:
        h = data[pos:pos + 4]
        prev = ht.get(h)
        ht[h] = pos
        if prev is not None and 0 < pos - prev <= 65535:
            ml = 4
            while pos + ml < n and data[prev + ml] == data[pos + ml]:
                ml += 1
            lit_len = pos - anchor
            tok = (min(lit_len, 15) << 4) | min(ml - 4, 15)
            out.append(tok)
            if lit_len >= 15:
                rem = lit_len - 15
                while rem >= 255:
                    out.append(255)
                    rem -= 255
                out.append(rem)
            out.extend(data[anchor:pos])
            off = pos - prev
            out.append(off & 0xFF)
            out.append((off >> 8) & 0xFF)
            if ml - 4 >= 15:
                rem = (ml - 4) - 15
                while rem >= 255:
                    out.append(255)
                    rem -= 255
                out.append(rem)
            pos += ml
            anchor = pos
        else:
            pos += 1
    lit_len = n - anchor
    tok = min(lit_len, 15) << 4
    out.append(tok)
    if lit_len >= 15:
        rem = lit_len - 15
        while rem >= 255:
            out.append(255)
            rem -= 255
        out.append(rem)
    out.extend(data[anchor:])
    return bytes(out)


def bgr_to_rgb12(bgr) -> int:
    b, g, r = int(bgr[0]), int(bgr[1]), int(bgr[2])
    return ((r >> 4) << 8) | ((g >> 4) << 4) | (b >> 4)


def encode_plane_rle(cur_bpl: np.ndarray, ref_bpl: np.ndarray) -> bytes:
    """
    Koduje 1200 blokow 16x16 (cur_bpl: H x 80 uint8) wzgledem ref_bpl.
    Tagi zgodne z axv_decode_plane w uni_player.s:
      0x00..0x7F: SKIP (tag+1)
      0x80: FILL_ZERO, 0x81: FILL_ONE
      0x82: FILL_RUN_ZERO (+cnt.u8), 0x83: FILL_RUN_ONE (+cnt.u8)
      0x86: RAW (32B), 0x87: XOR_REF (32B)
    """
    # Widok (30, 40, 16) jako uint16 big-endian
    c_u16 = cur_bpl.reshape(BH, 16, BW, 2).transpose(0, 2, 1, 3).reshape(BH * BW, 32)
    r_u16 = ref_bpl.reshape(BH, 16, BW, 2).transpose(0, 2, 1, 3).reshape(BH * BW, 32)

    out = bytearray()
    i = 0
    nb = BH * BW
    while i < nb:
        cb = c_u16[i]
        rb = r_u16[i]
        if np.array_equal(cb, rb):
            run = 1
            while i + run < nb and run < 128 and np.array_equal(c_u16[i + run], r_u16[i + run]):
                run += 1
            out.append(run - 1)
            i += run
            continue
        if not cb.any():
            run = 1
            while i + run < nb and run < 256 and not c_u16[i + run].any():
                run += 1
            if run == 1:
                out.append(0x80)
            else:
                out.append(0x82)
                out.append(run - 1)
            i += run
            continue
        if (cb == 255).all():
            run = 1
            while i + run < nb and run < 256 and (c_u16[i + run] == 255).all():
                run += 1
            if run == 1:
                out.append(0x81)
            else:
                out.append(0x83)
                out.append(run - 1)
            i += run
            continue
        # Porownaj surowy blok z XOR wzgledem ref (jezeli XOR ma wiecej zer, zostaw XOR pod LZ4!)
        xr = np.bitwise_xor(cb, rb)
        if np.count_nonzero(xr) < np.count_nonzero(cb):
            out.append(0x87)
            out.extend(xr.tobytes())
        else:
            out.append(0x86)
            out.extend(cb.tobytes())
        i += 1
    if len(out) & 1:
        out.append(0x00)
    return bytes(out)


def extract_gradient60(frame_bgr: np.ndarray) -> bytes:
    """Wyznacza 60-paskowy gradient Coppera COLOR0 z najczestszego koloru tla w pasie."""
    out = bytearray()
    strip_h = H // 60  # 8 linii na pas
    for s in range(60):
        band = frame_bgr[s * strip_h:(s + 1) * strip_h, :, :]
        # Wez probke tła (boki ekranu + jasniejsze obszary lub mediana)
        flat = band.reshape(-1, 3)
        med = np.median(flat, axis=0)
        # Lekko przyciemnij tło zeby czarna kreska i akcenty mialy swietny kontrast
        col = np.clip(med * 0.92, 0, 255).astype(np.uint8)
        out.extend(struct.pack(">H", bgr_to_rgb12(col)))
    return bytes(out)


def extract_spr0(frame_bgr: np.ndarray):
    """
    Wyznacza najbarwniejszy / najbardziej kontrastowy obszar 16x16 jako sprzetowy sprite SPR0.
    Zwraca (hstart, vstart, pal3_rgb12_bytes, spr_data_64_bytes).
    """
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1].astype(np.float32)
    val = hsv[:, :, 2].astype(np.float32)
    score = sat * val
    # Ogranicz do srodka ekranu (unikamy pasow letterboxu)
    score[:48, :] = 0
    score[H - 48:, :] = 0
    # Suma w oknie 16x16 przez blur
    win = cv2.blur(score, (16, 16))
    _, max_val, _, max_loc = cv2.minMaxLoc(win)
    cx, cy = max_loc
    x0 = max(0, min(W - 16, cx - 8))
    y0 = max(0, min(H - 16, cy - 8))
    patch = frame_bgr[y0:y0 + 16, x0:x0 + 16]

    # Kwantyzacja do 3 kolorow sprita (0 = przezroczysty)
    pts = patch.reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 6, 2.0)
    _, labels, centers = cv2.kmeans(pts, 3, None, criteria, 1, cv2.KMEANS_PP_CENTERS)
    labels = labels.reshape(16, 16) + 1  # 1..3
    pal3 = b"".join(struct.pack(">H", bgr_to_rgb12(c)) for c in centers)

    # 16 wierszy x (plane0.u16 BE, plane1.u16 BE) = 64 B
    spr_bytes = bytearray()
    for y in range(16):
        p0 = 0
        p1 = 0
        for x in range(16):
            idx = int(labels[y, x])
            bit = 15 - x
            if idx & 1:
                p0 |= (1 << bit)
            if idx & 2:
                p1 |= (1 << bit)
        spr_bytes.extend(struct.pack(">HH", p0, p1))

    # Konwersja wspolrzednych 640x480 LACE -> HSTART (9-bit LORES) / VSTART
    hstart = 128 + (x0 // 2)
    vstart = 0x2C + (y0 // 2)
    return hstart, vstart, pal3, bytes(spr_bytes)


def frame_to_2bpl_with_ink(frame_bgr: np.ndarray, bayer_tile: np.ndarray):
    """
    Styl cel-shading (jak gra XIII):
      - Wygładzenie bilateralFilter -> czyste, płaskie plamy koloru bez szumu i ditheringu!
      - Czysta, wyrazista czarna kreska (adaptiveThreshold po wygladzeniu + morfologia)
      - 3 czyste poziomy tonu: 0 = tło (Copper gradient), 2 = półcień/akcent, 3 = jasne światło
      - Kolor 1 = głęboki czarny tusz (kontur komiksowy)
    """
    # Lekko podciągnij rozdzielczość z bazy 320x240 dla czystych plam
    small = cv2.resize(frame_bgr, (320, 240), interpolation=cv2.INTER_AREA)
    # Cel-shading: spłaszcz tekstury zachowując ostre krawędzie
    smooth = cv2.bilateralFilter(small, d=7, sigmaColor=55, sigmaSpace=55)
    up = cv2.resize(smooth, (W, H), interpolation=cv2.INTER_LINEAR)

    gray = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
    # Czysta czarna kreska w stylu XIII (wyraźna, bez pojedynczych kropek)
    edges = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 13, 9
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, kernel)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)

    # Czyste plamy tonów (bez ziarnistego Bayera -> ostrzejszy obraz i mniejszy plik!)
    idx = np.zeros((H, W), dtype=np.uint8)
    idx[gray > 98] = 2
    idx[gray > 172] = 3
    idx[edges > 127] = 1

    # Wylicz 24-bitowa palete AGA z klatki (k0=tlo srednie, k1=czarny tusz, k2=akcent, k3=jasny)
    m0 = idx == 0
    m2 = idx == 2
    m3 = idx == 3
    c0 = np.median(up[m0], axis=0) if m0.any() else np.array([28, 22, 18])
    c1 = np.array([10, 8, 12])   # głęboki czarny tusz
    c2 = np.median(up[m2], axis=0) if m2.any() else np.array([108, 136, 176])
    c3 = np.median(up[m3], axis=0) if m3.any() else np.array([236, 234, 240])
    pal24 = bytearray()
    for c in (c0, c1, c2, c3):
        b, g, r = int(np.clip(c[0], 0, 255)), int(np.clip(c[1], 0, 255)), int(np.clip(c[2], 0, 255))
        pal24.extend((r, g, b))

    # Spakuj do 2 bitplanow (H x 80 uint8)
    p0 = (idx & 1).astype(np.uint8)
    p1 = ((idx >> 1) & 1).astype(np.uint8)
    bpl1 = np.packbits(p0, axis=1)
    bpl2 = np.packbits(p1, axis=1)
    return bpl1, bpl2, bytes(pal24)


def compute_scene_palette_15(frames_smooth):
    """Wyznacza spójną 15-kolorową paletę BGR dla sceny (indeks 0 = najczęstsze tło, indeks 1 = czarny tusz)."""
    samples = []
    for fr in frames_smooth[::max(1, len(frames_smooth) // 16)]:
        s = cv2.resize(fr, (80, 60), interpolation=cv2.INTER_AREA)
        samples.append(s.reshape(-1, 3))
    pts = np.vstack(samples).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0)
    _, labels, centers = cv2.kmeans(pts, 15, None, criteria, 1, cv2.KMEANS_PP_CENTERS)
    # Posortuj od najczestszego koloru -> 0 = dominujace tlo
    counts = np.bincount(labels.flatten(), minlength=15)
    order = np.argsort(-counts)
    pal_bgr = np.zeros((16, 3), dtype=np.uint8)
    pal_bgr[0] = np.clip(centers[order[0]], 0, 255).astype(np.uint8)
    pal_bgr[1] = np.array([10, 8, 12], dtype=np.uint8)  # gleboki czarny tusz (indeks 1)
    for k in range(1, 15):
        pal_bgr[k + 1] = np.clip(centers[order[k]], 0, 255).astype(np.uint8)
    return pal_bgr


def frame_to_4bpl_xiii(frame_bgr: np.ndarray, pal_bgr: np.ndarray):
    """
    Styl cel-shading (jak gra XIII) w 16 kolorach (4 bitplany, 640x480):
      - Wygładzenie bilateralFilter -> czyste, płaskie plamy koloru bez szumu i ditheringu!
      - Najbliższy kolor ze spójnej palety 16 barw (indeks 1 = czarny tusz)
      - Wyraźna czarna kreska adaptiveThreshold na indeksie 1
    """
    small = cv2.resize(frame_bgr, (320, 240), interpolation=cv2.INTER_AREA)
    smooth = cv2.bilateralFilter(small, d=7, sigmaColor=55, sigmaSpace=55)
    up = cv2.resize(smooth, (W, H), interpolation=cv2.INTER_LINEAR)

    gray = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 13, 9
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, kernel)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)

    # Kwantyzacja do 15 kolorow palety (bez tuszu nr 1) na mniejszym obrazie 320x240 dla szybkosci i czystosci!
    cand_idx = np.array([0] + list(range(2, 16)), dtype=np.uint8)
    cand_bgr = pal_bgr[cand_idx].astype(np.int32)
    pix = smooth.reshape(-1, 1, 3).astype(np.int32)
    dists = np.sum((pix - cand_bgr[None, :, :]) ** 2, axis=2)
    best = cand_idx[np.argmin(dists, axis=1)].reshape(240, 320)
    idx = cv2.resize(best, (W, H), interpolation=cv2.INTER_NEAREST)
    idx[edges > 127] = 1

    bpls = [np.packbits(((idx >> b) & 1).astype(np.uint8), axis=1) for b in range(4)]
    return bpls


def main():
    src_mp4 = sys.argv[1] if len(sys.argv) > 1 else "/home/malek69/amiga1200-vector-engine/demos/hero/hero.mp4"
    out_v64 = sys.argv[2] if len(sys.argv) > 2 else "/home/malek69/.gemini/antigravity/brain/d03549f9-e4ba-441e-b9c2-b2a9dd2143a1/scratch/hero_hybrid.v64"
    start_sec = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
    max_frames = int(sys.argv[4]) if len(sys.argv) > 4 else 250  # 10 s @ 25 FPS

    cap = cv2.VideoCapture(src_mp4)
    fps_src = cap.get(cv2.CAP_PROP_FPS) or 25.0
    cap.set(cv2.CAP_PROP_POS_MSEC, start_sec * 1000.0)

    frames_raw = []
    step = max(1, int(round(fps_src / 25.0)))
    idx_read = 0
    while len(frames_raw) < max_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if idx_read % step != 0:
            idx_read += 1
            continue
        idx_read += 1
        frames_raw.append(cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA))
    cap.release()

    # Wykryj ciecia scen (prosta roznica jasnosci/koloru na miniaturze 40x30) i przypisz spojna palete 16 kolorow kazdej scenie!
    scene_starts = [0]
    prev_t = cv2.resize(frames_raw[0], (40, 30), interpolation=cv2.INTER_AREA).astype(np.float32)
    for idx_f in range(1, len(frames_raw)):
        cur_t = cv2.resize(frames_raw[idx_f], (40, 30), interpolation=cv2.INTER_AREA).astype(np.float32)
        diff = float(np.mean(np.abs(cur_t - prev_t)))
        if diff > 28.0 and (idx_f - scene_starts[-1]) >= 20:
            scene_starts.append(idx_f)
        prev_t = cur_t

    scene_palettes = {}
    for s_i, st in enumerate(scene_starts):
        en = scene_starts[s_i + 1] if (s_i + 1 < len(scene_starts)) else len(frames_raw)
        pal_bgr = compute_scene_palette_15(frames_raw[st:en])
        scene_palettes[st] = (pal_bgr, b"".join(struct.pack(">H", bgr_to_rgb12(c)) for c in pal_bgr))
    print(f"Wykryto scen: {len(scene_starts)} (odswiezanie palety 16c na cieciach)")

    refs = [np.zeros((H, BPL_STRIDE), dtype=np.uint8) for _ in range(4)]
    raw_stream = bytearray()
    written = 0
    cur_pal_bgr = None

    for f_i, frame_rs in enumerate(frames_raw):
        fbuf = bytearray()
        if f_i in scene_palettes:
            cur_pal_bgr, pal16_bytes = scene_palettes[f_i]
            # Paleta 16 kolorow RGB12 (op=16 -> UMF_PAL16 w VBL, zero tearingu!)
            fbuf.extend(struct.pack(">H", 16))
            fbuf.extend(pal16_bytes)

        bpls = frame_to_4bpl_xiii(frame_rs, cur_pal_bgr)
        hstart, vstart, spr_pal, spr_img = extract_spr0(frame_rs)

        # Sprzetowy sprite SPR0 (op=13 pozycja, op=14 paleta+16x16 obraz)
        fbuf.extend(struct.pack(">HHH", 13, hstart, vstart))
        fbuf.extend(struct.pack(">H", 14))
        fbuf.extend(spr_pal)
        fbuf.extend(spr_img)
        # Bloki rastrowe 16x16 na bpl0..bpl3 (op=3)
        for p_i in range(4):
            fbuf.extend(struct.pack(">HH", 3, p_i))
            fbuf.extend(encode_plane_rle(bpls[p_i], refs[p_i]))
        # Koniec klatki (op=0)
        fbuf.extend(struct.pack(">H", 0))

        raw_stream.extend(struct.pack(">I", len(fbuf)))
        raw_stream.extend(fbuf)
        refs = bpls
        written += 1
        if written % 250 == 0:
            print(f"  Zakodowano {written}/{len(frames_raw)} kl. ({written/25.0:.0f} s)...", flush=True)

    # Zapisz naglowek UMFL (flags: 0x08 = 25 FPS | 0x20 = 4 bpl 16 kolorow -> 0x28!)
    os.makedirs(os.path.dirname(out_v64), exist_ok=True)
    BLK = 65536
    comp_total = 0
    with open(out_v64, "wb") as f:
        f.write(struct.pack(">4sIII", b"UMFL", written, 14075, 0x28))
        for off in range(0, len(raw_stream), BLK):
            chunk = bytes(raw_stream[off:off + BLK])
            comp = lz4_block_compress(chunk)
            if len(comp) < len(chunk):
                f.write(struct.pack(">II", len(comp), len(chunk)))
                f.write(comp)
                comp_total += 8 + len(comp)
            else:
                f.write(struct.pack(">II", 0x80000000 | len(chunk), len(chunk)))
                f.write(chunk)
                comp_total += 8 + len(chunk)
        f.write(struct.pack(">II", 0, 0))

    raw_kb = len(raw_stream) / 1024.0
    cmp_kb = (16 + comp_total + 8) / 1024.0
    avg_b = (comp_total / written) if written else 0
    print(f"OK: {out_v64}")
    print(f"Klatek: {written} ({written / 25.0:.1f} s @ 25 FPS, 640x480)")
    print(f"Surowo: {raw_kb:.1f} KB | LZ4 UMFL: {cmp_kb:.1f} KB ({avg_b:.0f} B/kl.)")
    print(f"Szacunek dla calego HERO (148 s): ~{(avg_b * 3700) / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    main()
