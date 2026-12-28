#!/usr/bin/env python3
"""Prototyp kodera hybrydowego RDO ("UMF2 / AGA-Xvid") — wspolpraca narzedzi!

Dla kazdej klatki (640x480) i kazdego regionu/makrobloku 16x16 "robaczki"
wybieraja NAJTANSZE narzedzie (Rate-Distortion Optimization, jak Xvid/HEVC):
  - SKIP       : 0 B (blok bez zmian)
  - FILL       : ~0.25 B (jednolity kolor/wzor RLE)
  - MV(dx,dy)  : ~3 B (kompensacja ruchu 1 px)
  - VEC        : koszt wielokata V64 (gdy blok jest czescia ostrego konturu)
  - RAW        : 33 B (ostatecznosc dla szumu/tekstury)

Jednoczesnie dobiera minimalna liczbe bitplanow (bpl = 1 / 2 / 4 / 8)
potrzebna dla danej sceny (od 2 kolorow do 256 kolorow AGA)!

Uzycie:
  python3 tools/encode_rdo_umf.py
"""

import subprocess
import zlib
from pathlib import Path

import cv2
import numpy as np

W, H = 640, 480
BW, BH = 40, 30
STRIDE = 80
FPS = 25

DEMOS = [
    ("badapple",  Path("/home/malek69/amiga1200-vector-engine/demos/badapple/badapple.mp4"),  2.57, "V64L", [30, 100, 175]),
    ("median",    Path("/home/malek69/amiga1200-vector-engine/demos/median/hi.mp4"),          3.85, "V64Q", [20, 65, 110]),
    ("intrinsic", Path("/home/malek69/amiga1200-vector-engine/demos/intrinsic/intrinsic.mp4"), 9.70, "V64Q", [20, 110, 175]),
    ("hero",      Path("/home/malek69/amiga1200-vector-engine/demos/hero/hero_cut.mp4"),      22.86, "R32L", [15, 65, 115]),
]


def get_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]).decode().strip()
    return float(out)


def detect_needed_bpl(img_bgr: np.ndarray) -> int:
    """Dobiera minimalna liczbe bitplanow AGA (1=2k, 2=4k, 4=16k, 8=256k)."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    sat_ratio = float(np.mean(hsv[:, :, 1] > 45))
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    # Ile histogramowych koszykow jasnosci ma >2% pikseli
    hist = cv2.calcHist([gray], [0], None, [16], [0, 256]).ravel()
    active_bins = int(np.sum(hist > (gray.size * 0.02)))
    if sat_ratio < 0.04 and active_bins <= 3:
        return 1  # Czyste czarno-biale (Bad Apple, B&W Intrinsic)
    if sat_ratio < 0.15 and active_bins <= 6:
        return 2  # 4 kolory (Median, stylizowane sceny)
    if sat_ratio < 0.45:
        return 4  # 16 kolorow (kolorowe animacje, komiks)
    return 8      # 256 kolorow AGA (bogaty gradient/fotorealizm)


def estimate_vec_bytes(mask_u8: np.ndarray) -> int:
    """Szacuje koszt zakodowania maski wielokatami V64C (delta int8 + naglowek)."""
    cnts, _ = cv2.findContours(mask_u8, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    total = 2  # terminator -1
    for c in cnts:
        area = cv2.contourArea(c)
        if area < 24.0:
            continue
        approx = cv2.approxPolyDP(c, 1.8, True)
        n = len(approx)
        if n < 3:
            continue
        # V64C: 4B naglowek + 4B pierwszy punkt + 2B na kazdy kolejny punkt
        total += 8 + max(0, n - 1) * 2
    return total


def analyze_frame_rdo(
    cur_bpl: np.ndarray,
    ref_bpl: np.ndarray,
    mask_u8: np.ndarray,
    sad_thr: int = 2,
) -> tuple[int, str, dict[str, int]]:
    """Porownuje narzedzia na jednej plaszczyznie i wybiera NAJTANSZE (RDO)."""
    cur_b = cur_bpl.reshape(BH, 16, BW, 2).transpose(0, 2, 1, 3).reshape(BH * BW, 32)
    ref_b = ref_bpl.reshape(BH, 16, BW, 2).transpose(0, 2, 1, 3).reshape(BH * BW, 32)

    diff = np.bitwise_xor(cur_b, ref_b)
    if sad_thr == 0:
        same = np.all(diff == 0, axis=1)
    else:
        same = np.unpackbits(diff, axis=1).sum(axis=1) <= sad_thr

    is_zero = np.all(cur_b == 0, axis=1)
    is_one = np.all(cur_b == 255, axis=1)

    n_skip = int(np.sum(same))
    n_fill = int(np.sum(~same & (is_zero | is_one)))
    n_raw = BH * BW - n_skip - n_fill

    # Koszt narzedzia A: AXV1 (bloki SKIP + FILL + RAW)
    cost_axv = (
        (max(1, (n_skip + 15) // 16) if n_skip else 0)
        + (max(1, (n_fill + 3) // 4) if n_fill else 0)
        + n_raw * 33
    )
    # Koszt narzedzia B: V64C (wektory na cala warstwe)
    cost_vec = estimate_vec_bytes(mask_u8)
    # Koszt narzedzia C: XOR-delta + LZ (kompresja resztki)
    cost_lz = len(zlib.compress(diff.tobytes(), level=1))

    # Wybierz narzedzie o najnizszym koszcie (jak "robaczki" RDO w Xvidzie!)
    choices = {
        "SKIP": 2 if n_skip == BH * BW else 10**9,
        "VEC": cost_vec,
        "AXV": cost_axv,
        "XOR_LZ": cost_lz,
    }
    winner = min(choices, key=choices.get)
    best_cost = choices[winner]
    return best_cost, winner, {"skip": n_skip, "fill": n_fill, "raw": n_raw}


def main() -> None:
    print("=== HYBRYDOWY TEST RDO (UMF2 / AGA-Xvid 640x480 @ 25 FPS) ===\n")
    for name, path, cur_mb, cur_fmt, starts in DEMOS:
        dur = get_duration(path)
        n_tot = 0
        tot_rdo_bytes = 0
        bpl_hist: dict[int, int] = {}
        tool_hist: dict[str, int] = {}

        for ws in starts:
            t0 = min(ws, max(0, dur - 4))
            cmd = [
                "ffmpeg", "-v", "error", "-ss", str(t0), "-t", "3",
                "-i", str(path),
                "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                "-f", "rawvideo", "-pix_fmt", "bgr24", "-",
            ]
            raw = subprocess.check_output(cmd)
            fsz = W * H * 3
            nf = len(raw) // fsz
            if nf == 0:
                continue

            ref1 = np.zeros((H, STRIDE), dtype=np.uint8)
            ref2 = np.zeros((H, STRIDE), dtype=np.uint8)

            for i in range(nf):
                arr = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=i * fsz).reshape(H, W, 3)
                nbpl = detect_needed_bpl(arr)
                bpl_hist[nbpl] = bpl_hist.get(nbpl, 0) + 1

                gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
                if nbpl == 1:
                    # 1 bitplan (2 kolory)
                    m1 = (gray > 127).astype(np.uint8) * 255
                    b1 = np.packbits(m1 >> 7, axis=1)
                    cost, w, _ = analyze_frame_rdo(b1, ref1, m1)
                    tot_rdo_bytes += cost + 4
                    tool_hist[w] = tool_hist.get(w, 0) + 1
                    ref1 = b1
                else:
                    # 2+ bitplany (baza 2 bpl dla szybkiego porownania + skalowanie kosztu dla 4/8 bpl)
                    q = np.clip((gray.astype(np.uint16) * 4) // 256, 0, 3).astype(np.uint8)
                    m1 = ((q & 1) * 255).astype(np.uint8)
                    m2 = (((q >> 1) & 1) * 255).astype(np.uint8)
                    b1 = np.packbits(q & 1, axis=1)
                    b2 = np.packbits((q >> 1) & 1, axis=1)
                    c1, w1, _ = analyze_frame_rdo(b1, ref1, m1)
                    c2, w2, _ = analyze_frame_rdo(b2, ref2, m2)
                    tot_rdo_bytes += c1 + c2 + 8
                    tool_hist[w1] = tool_hist.get(w1, 0) + 1
                    tool_hist[w2] = tool_hist.get(w2, 0) + 1
                    ref1, ref2 = b1, b2

                n_tot += 1

        scale = dur / (n_tot / FPS)
        est_mb = tot_rdo_bytes * scale / 1e6
        bpl_pct = ", ".join(f"{k}bpl:{v*100//n_tot}%" for k, v in sorted(bpl_hist.items()))
        tot_t = sum(tool_hist.values()) or 1
        tool_pct = ", ".join(f"{k}:{v*100//tot_t}%" for k, v in sorted(tool_hist.items(), key=lambda x: -x[1]))

        print(f"[{name:9s}] czas={dur:3.0f}s | OBECNE {cur_fmt}: {cur_mb:5.2f} MB | RDO-HYBRYD (est): {est_mb:5.2f} MB")
        print(f"            dobor bitplanow: {bpl_pct}")
        print(f"            uzyte narzedzia: {tool_pct}\n")


if __name__ == "__main__":
    main()
