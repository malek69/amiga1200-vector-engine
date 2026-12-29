#!/usr/bin/env python3
"""
Czysty koder 640x480 @ 25 FPS (UMFL 4 bpl = 16 kolorow + 24-bit paleta AGA w Copper VBL):
  1. Brak adaptiveThreshold / bilateralFilter — naturalny obraz oryginalu!
  2. Delikatne wyostrzenie (unsharp mask) przed kwantyzacja.
  3. 24-bit paleta AGA (op=17: LOCT=0/1 w Copper liscie = ZERO tearingu!)
     odswiezana na cieciach scen.
"""
import os
import struct
import sys
import cv2
import numpy as np

from build_hero_hybrid_umfl import (
    W, H, BPL_STRIDE, encode_plane_rle, lz4_block_compress,
)


def compute_scene_palette_16(frames_bgr):
    """Wyznacza 16 naturalnych kolorow BGR dla sceny (bez sztucznego indeksu tuszu!)."""
    samples = []
    step = max(1, len(frames_bgr) // 16)
    for fr in frames_bgr[::step]:
        s = cv2.resize(fr, (80, 60), interpolation=cv2.INTER_AREA)
        samples.append(s.reshape(-1, 3))
    pts = np.vstack(samples).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 15, 1.0)
    _, labels, centers = cv2.kmeans(pts, 16, None, criteria, 1, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten(), minlength=16)
    order = np.argsort(-counts)
    return np.clip(centers[order], 0, 255).astype(np.uint8)


def pal_bgr_to_rgb24_bytes(pal_bgr: np.ndarray) -> bytes:
    out = bytearray()
    for c in pal_bgr:
        out.extend((int(c[2]), int(c[1]), int(c[0])))
    return bytes(out)


def unsharp_mask(img_bgr: np.ndarray) -> np.ndarray:
    """Delikatne wyostrzenie (naturalna kreska, zero sztucznego markera)."""
    blur = cv2.GaussianBlur(img_bgr, (0, 0), 1.0)
    return cv2.addWeighted(img_bgr, 1.35, blur, -0.35, 0)


def quantize_4bpl(img_bgr: np.ndarray, pal_bgr: np.ndarray):
    """Kwantyzacja do 16 kolorow z 24-bitowej palety na pelnym 640x480."""
    # Najpierw dla szybkosci i czystosci kwantyzujemy na 320x240, a potem ostro w gore (albo pelne 640x480 dla ostrej kreski)
    small = cv2.resize(img_bgr, (320, 240), interpolation=cv2.INTER_AREA)
    pix = small.reshape(-1, 1, 3).astype(np.int32)
    cand = pal_bgr.astype(np.int32)
    dists = np.sum((pix - cand[None, :, :]) ** 2, axis=2)
    idx_s = np.argmin(dists, axis=1).reshape(240, 320).astype(np.uint8)
    idx = cv2.resize(idx_s, (W, H), interpolation=cv2.INTER_NEAREST)
    return [np.packbits(((idx >> b) & 1).astype(np.uint8), axis=1) for b in range(4)]


def main():
    src_mp4 = sys.argv[1]
    out_v64 = sys.argv[2]
    start_sec = float(sys.argv[3]) if len(sys.argv) > 3 else 35.0
    max_frames = int(sys.argv[4]) if len(sys.argv) > 4 else 150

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
        rs = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
        frames_raw.append(unsharp_mask(rs))
    cap.release()

    # Wykryj ciecia scen
    scene_starts = [0]
    prev_t = cv2.resize(frames_raw[0], (40, 30), interpolation=cv2.INTER_AREA).astype(np.float32)
    for i in range(1, len(frames_raw)):
        cur_t = cv2.resize(frames_raw[i], (40, 30), interpolation=cv2.INTER_AREA).astype(np.float32)
        if float(np.mean(np.abs(cur_t - prev_t))) > 28.0 and (i - scene_starts[-1]) >= 20:
            scene_starts.append(i)
        prev_t = cur_t

    scene_palettes = {}
    for s_i, st in enumerate(scene_starts):
        en = scene_starts[s_i + 1] if (s_i + 1 < len(scene_starts)) else len(frames_raw)
        pal_bgr = compute_scene_palette_16(frames_raw[st:en])
        scene_palettes[st] = (pal_bgr, pal_bgr_to_rgb24_bytes(pal_bgr))
    print(f"Wykryto scen: {len(scene_starts)} (24-bit paleta AGA w Copper VBL)")

    refs = [np.zeros((H, BPL_STRIDE), dtype=np.uint8) for _ in range(4)]
    raw_stream = bytearray()
    cur_pal = None
    written = 0

    for f_i, fr in enumerate(frames_raw):
        fbuf = bytearray()
        if f_i in scene_palettes:
            cur_pal, pal24_bytes = scene_palettes[f_i]
            # op=17: 24-bit paleta 16 kolorow przez Copper LOCT=0/1 (ZERO tearingu!)
            fbuf.extend(struct.pack(">H", 17))
            fbuf.extend(pal24_bytes)

        bpls = quantize_4bpl(fr, cur_pal)
        for p_i in range(4):
            fbuf.extend(struct.pack(">HH", 3, p_i))
            fbuf.extend(encode_plane_rle(bpls[p_i], refs[p_i]))
        fbuf.extend(struct.pack(">H", 0))

        raw_stream.extend(struct.pack(">I", len(fbuf)))
        raw_stream.extend(fbuf)
        refs = bpls
        written += 1
        if written % 250 == 0:
            print(f"  Zakodowano {written}/{len(frames_raw)} kl. ({written/25.0:.0f} s)...", flush=True)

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
    print(f"Klatek: {written} ({written / 25.0:.1f} s @ 25 FPS, 640x480, 16 kol. 24-bit AGA)")
    print(f"Surowo: {raw_kb:.1f} KB | LZ4 UMFL: {cmp_kb:.1f} KB ({avg_b:.0f} B/kl.)")
    print(f"Szacunek dla calego HERO (148 s): ~{(avg_b * 3700) / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    main()
