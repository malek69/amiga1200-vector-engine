#!/usr/bin/env python3
"""Koder komiksowy HERO (styl Moebius / Another World) dla UNI_PLAY (V64G).

Wykorzystuje:
  - op = -6: 24-bit paleta AGA (granat, stalowy niebieski, cieply krem, czarny tusz)
  - op = -5 / -4: sprzetowy sprite SPR0 (+3 zywe kolory: zloto/pomarancz/biel,
    automatycznie sledzacy najjasniejszy/najcieplejszy akcent w klatce!)
  - bpl1 + bpl2 (640x480 @ 25 FPS): czysty tusz komiksowy (adaptiveThreshold)
    + plaskie cieniowanie, zakodowane V64C (delta int8) + LZ4 -9!

Uzycie:
  python3 tools/build_hero_comic.py <input.mp4> <out.v64> [--start S] [--seconds N]
"""

import argparse
import struct
import subprocess
from pathlib import Path

import cv2
import numpy as np

from encode_v64g import enc_poly_v64c, pack_v64g_lz4

W, H = 640, 480
OP_END = -1
OP_SPR0_POS = -4
OP_SPR0_DATA = -5
OP_PAL24 = -6


def build_glow_sprite_16x16() -> bytes:
    """16x16 swiecacy akcent (gwiazda/blask) z 3 dodatkowymi kolorami sprita SPR0."""
    words = [
        (0x0000, 0x0180), (0x0000, 0x03c0), (0x0180, 0x07e0), (0x03c0, 0x0ff0),
        (0x07e0, 0x1ff8), (0x0ff0, 0x3ffc), (0x1ff8, 0x7ffe), (0x3ffc, 0xffff),
        (0x3ffc, 0xffff), (0x1ff8, 0x7ffe), (0x0ff0, 0x3ffc), (0x07e0, 0x1ff8),
        (0x03c0, 0x0ff0), (0x0180, 0x07e0), (0x0000, 0x03c0), (0x0000, 0x0180),
    ]
    return b"".join(struct.pack(">HH", a, b) for a, b in words)


def encode_comic(src: Path, out_path: Path, start_s: int, seconds: int, fps: int = 25) -> None:
    cmd = [
        "ffmpeg", "-v", "error", "-ss", str(start_s),
        *(["-t", str(seconds)] if seconds > 0 else []),
        "-i", str(src),
        "-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-",
    ]
    raw = subprocess.check_output(cmd)
    fsz = W * H * 3
    nf = len(raw) // fsz
    if nf == 0:
        raise RuntimeError("Brak klatek")

    stream = bytearray()
    prev_small = None
    spr_blob = build_glow_sprite_16x16()
    k2 = np.ones((2, 2), dtype=np.uint8)
    skipped = 0

    for i in range(nf):
        bgr = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=i * fsz).reshape(H, W, 3)
        sm = cv2.resize(bgr, (64, 48), interpolation=cv2.INTER_AREA)

        if prev_small is not None and float(np.mean(np.abs(sm.astype(np.int16) - prev_small.astype(np.int16)))) < 0.6:
            stream.extend(struct.pack(">H", 0))
            skipped += 1
            continue
        prev_small = sm

        ops = bytearray()
        if i == 0:
            # 24-bit paleta komiksowa (00=granat, 01=niebieski, 10=bursztyn/krem, 11=tusz)
            ops.extend(struct.pack(
                ">h12B", OP_PAL24,
                16, 18, 42,
                74, 118, 178,
                246, 206, 148,
                8, 6, 12,
            ))
            # Sprzetowy sprite SPR0: +3 zywe kolory (czerwien/pomarancz/bialy blask!)
            ops.extend(struct.pack(">h3H", OP_SPR0_DATA, 0x0F32, 0x0FA2, 0x0FFF))
            ops.extend(spr_blob)

        # Sledz najcieplejszy / najjasniejszy punkt w klatce dla sprita SPR0!
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        # Maska cieplych barw (wysokie R, nizsze B)
        warm = bgr[:, :, 2].astype(np.int16) - bgr[:, :, 0].astype(np.int16)
        score = cv2.resize(warm.clip(0, 255).astype(np.uint8), (80, 60), interpolation=cv2.INTER_AREA)
        _, max_v, _, max_loc = cv2.minMaxLoc(score)
        if max_v > 65:
            px = max_loc[0] * 8
            py = max_loc[1] * 8
            # Konwersja na wspolrzedne sprita SPR0 PAL HIRES LACE
            hx = max(129, min(449, 129 + (px // 2)))
            vy = max(44, min(260, 44 + (py // 2)))
            ops.extend(struct.pack(">hHH", OP_SPR0_POS, hx, vy))

        # 1. Czysty tusz komiksowy (adaptiveThreshold bez rozmywania konturow!)
        g_sm = cv2.medianBlur(gray, 3)
        ink = cv2.adaptiveThreshold(g_sm, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 8)
        # Usun pojedyncze szumy 1px z tuszu
        ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, k2)

        # 2. Dwa poziomy plaskiego cieniowania (dokladnie jak w hero_comic_4x4.png!)
        light = gray >= 120
        mid = (gray >= 55) & (gray < 120)

        # Bitplany: 00=tlo, 01=mid, 10=light, 11=ink
        m1 = np.zeros((H, W), dtype=np.uint8)
        m2 = np.zeros((H, W), dtype=np.uint8)
        m1[mid] = 255
        m2[light] = 255
        ink_b = ink > 0
        m1[ink_b] = 255
        m2[ink_b] = 255

        # Wektory V64C (pelny RETR_LIST zachowuje twarze, oczy i szczegoly!)
        for plane_op, mask in ((0, m1), (2, m2)):
            mask[0, :] = 0
            mask[-1, :] = 0
            mask[:, 0] = 0
            mask[:, -1] = 0
            cnts, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) < 24.0:
                    continue
                ap = cv2.approxPolyDP(c, 1.8, True)
                if len(ap) >= 3:
                    pts = [(max(1, min(W - 2, int(p[0][0]))), max(1, min(H - 2, int(p[0][1])))) for p in ap]
                    ops.extend(enc_poly_v64c(plane_op, pts))

        ops.extend(struct.pack(">h", OP_END))
        if len(ops) % 2 == 1:
            ops.append(0)
        if len(ops) >= 65536:
            stream.extend(struct.pack(">H", 0))
            skipped += 1
            continue
        stream.extend(struct.pack(">H", len(ops)))
        stream.extend(ops)

    data = pack_v64g_lz4(nf, bytes(stream), fps=fps)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(
        f"OK COMIC: {out_path} ({len(data)/1e6:.2f} MB | raw={len(stream)/1e6:.2f} MB | "
        f"{nf} kl., skip={skipped}, {len(data)/nf:.1f} B/kl.)"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Koder komiksowy HERO (2 bpl + tusz + sprite SPR0)")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--seconds", type=int, default=0)
    ap.add_argument("--fps", type=int, default=25)
    a = ap.parse_args()
    encode_comic(a.input, a.output, a.start, a.seconds, a.fps)


if __name__ == "__main__":
    main()
