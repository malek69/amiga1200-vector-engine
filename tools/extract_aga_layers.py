#!/usr/bin/env python3
"""Ekstraktor warstw AGA z dowolnego wideo 640x480 (podejscie AGA-First!).

Dla kazdej klatki (640x480) oddziela:
  1. WARSTWA COPPER (COLOR0 co 4 linie = 60 paskow RGB12 = 120 B/klatke!)
     - mediana koloru kazdego pasa poziomego (odporna na male obiekty i napisy).
  2. WARSTWA BITPLANOW (1-2 bpl 640x480)
     - tylko piksele ROZNIACE SIE od gradientu Coppera (|rgb - grad| > thr)!
     - wynik: znacznie czystsza maska i mniejsze wielokaty V64!

Uzycie:
  python3 tools/extract_aga_layers.py <input.mp4> <out_preview.png> [--time 54]
"""

import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

W, H = 640, 480
STRIPS = 60  # co 8 linii w 640x480 (4 linie w niskiej rozdz. PAL)
STRIP_H = H // STRIPS


def rgb_to_rgb12_and_back(rgb: np.ndarray) -> tuple[int, np.ndarray]:
    r = int(round(rgb[0] / 17.0))
    g = int(round(rgb[1] / 17.0))
    b = int(round(rgb[2] / 17.0))
    r = max(0, min(15, r))
    g = max(0, min(15, g))
    b = max(0, min(15, b))
    val = (r << 8) | (g << 4) | b
    return val, np.array([r * 17, g * 17, b * 17], dtype=np.uint8)


def extract_copper_gradient(img_rgb: np.ndarray) -> tuple[list[int], np.ndarray]:
    """Wyciaga 60-paskowy gradient Coppera COLOR0 metoda mediany wierszy."""
    bg = np.zeros_like(img_rgb)
    pal12: list[int] = []
    for s in range(STRIPS):
        y0 = s * STRIP_H
        y1 = y0 + STRIP_H
        med = np.median(img_rgb[y0:y1].reshape(-1, 3), axis=0)
        c12, rgb_q = rgb_to_rgb12_and_back(med)
        pal12.append(c12)
        bg[y0:y1] = rgb_q
    return pal12, bg


def analyze_video_frame(src: Path, time_s: float, out_png: Path, thr: int = 38) -> None:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", str(time_s), "-i", str(src),
        "-frames:v", "1",
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    orig = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3)

    # 1. Warstwa Copper (120 B zamiast 38 400 B bitplanu!)
    pal12, bg = extract_copper_gradient(orig)

    # 2. Maska bitplanu = tylko to, co rozni sie od gradientu Coppera!
    diff = np.linalg.norm(orig.astype(np.float32) - bg.astype(np.float32), axis=2)
    fg_mask = (diff > thr).astype(np.uint8) * 255
    fg_ratio = float(np.mean(fg_mask > 0)) * 100.0

    # Podglad: 1) oryginal, 2) sam Copper gradient (120 B!), 3) maska dla V64, 4) zlozenie AGA
    comp = bg.copy()
    fg_bool = fg_mask > 0
    if np.any(fg_bool):
        fg_col = np.median(orig[fg_bool], axis=0).astype(np.uint8)
        comp[fg_bool] = fg_col

    panels = [
        ("1. ORYGINAL", orig),
        (f"2. COPPER GRAD (120 B)", bg),
        (f"3. BITPLAN FG ({fg_ratio:.1f}%)", np.stack([fg_mask] * 3, axis=2)),
        ("4. ZLOZENIE (COP + 1 bpl)", comp),
    ]
    tw, th = 320, 240
    sheet = Image.new("RGB", (tw * 2, th * 2))
    for i, (lbl, arr) in enumerate(panels):
        im = Image.fromarray(arr).resize((tw, th), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 178, 16], fill=(0, 0, 0))
        dr.text((4, 2), lbl, fill=(255, 255, 140))
        sheet.paste(im, ((i % 2) * tw, (i // 2) * th))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    print(f"OK {out_png} | t={time_s}s | Copper=120B (60 paskow) | FG={fg_ratio:.1f}% ekranu | unik. kol. Copper={len(set(pal12))}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Ekstraktor warstw AGA (Copper + Bitplany)")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--time", type=float, default=54.0)
    ap.add_argument("--thr", type=int, default=38)
    a = ap.parse_args()
    analyze_video_frame(a.input, a.time, a.output, a.thr)


if __name__ == "__main__":
    main()
