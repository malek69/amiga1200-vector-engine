#!/usr/bin/env python3
"""Proceduralny remix Altair - Fluke w stylu AGA (format V64G dla UNI_PLAY).

4 kolorowe akty w 640x480 @ 25 FPS wykorzystujace WSZYSTKIE warstwy AGA:
  - op = -6: 24-bit paleta AGA (BPLCON3 LOCT=0/1)
  - op = -3: 60-paskowy dynamiczny Copper gradient COLOR0 (plynne tecze za 120 B!)
  - op = -5 / -4: sprzetowy sprite SPR0 (latajace slonce / orb, 4 B/klatke!)
  - op >= 0: ostre wielokaty wektorowe V64C (delta int8 + LZ4 -9)

Uzycie:
  python3 tools/build_fluke_aga_v64g.py [out.v64]
"""

import math
import struct
import sys
from pathlib import Path

from encode_v64g import enc_poly_v64c, pack_v64g_lz4

W, H = 640, 480
FPS = 25


def clamp_pt(x: float, y: float) -> tuple[int, int]:
    return max(2, min(W - 3, int(x))), max(2, min(H - 3, int(y)))


def rgb_to_12(r: float, g: float, b: float) -> int:
    ri = max(0, min(15, int(round(r * 15))))
    gi = max(0, min(15, int(round(g * 15))))
    bi = max(0, min(15, int(round(b * 15))))
    return (ri << 8) | (gi << 4) | bi


def copper_rainbow_grad(phase: float, mode: int) -> list[int]:
    """Generuje 60 paskow RGB12 dla Copper COLOR0 w zaleznosci od aktu."""
    out = []
    for i in range(60):
        u = i / 59.0
        if mode == 0:
            # Akt 1: gleboki granat -> karmin -> zloto -> ciemny fiolet
            r = 0.08 + 0.72 * (0.5 + 0.5 * math.sin(u * 4.2 + phase))
            g = 0.04 + 0.22 * (0.5 + 0.5 * math.sin(u * 5.0 + phase * 1.2 + 1.1))
            b = 0.16 + 0.48 * (0.5 + 0.5 * math.cos(u * 3.8 + phase * 0.8))
        elif mode == 1:
            # Akt 2: synthwave zachod (granat -> magenta -> pomarancz -> zloto -> morze)
            if u < 0.52:
                k = u / 0.52
                r = 0.05 + 0.95 * (k ** 1.4)
                g = 0.04 + 0.58 * (k ** 2.2)
                b = 0.18 + 0.30 * math.sin(k * math.pi)
            else:
                k = (u - 0.52) / 0.48
                r = 0.42 * (1.0 - k) + 0.06
                g = 0.08 * (1.0 - k) + 0.03
                b = 0.26 * (1.0 - k) + 0.12
        elif mode == 2:
            # Akt 3: zorza / tecza (płynna fala HSV->RGB)
            h = (u * 1.2 + phase * 0.25) % 1.0
            r = 0.12 + 0.65 * max(0.0, math.cos(h * 2 * math.pi))
            g = 0.12 + 0.65 * max(0.0, math.cos((h - 0.33) * 2 * math.pi))
            b = 0.16 + 0.65 * max(0.0, math.cos((h - 0.66) * 2 * math.pi))
        else:
            # Akt 4: final (kosmiczny cyjan-indygowy horyzont + zlota luna)
            r = 0.04 + 0.35 * math.exp(-((u - 0.55) * 6) ** 2)
            g = 0.08 + 0.55 * (0.5 + 0.5 * math.sin(u * 3.1 + phase * 0.5)) * 0.65
            b = 0.16 + 0.58 * (0.5 + 0.5 * math.cos(u * 2.5 - phase * 0.4)) * 0.75
        out.append(rgb_to_12(r, g, b))
    return out


def rotated_poly(cx: float, cy: float, r: float, sides: int, ang: float, ry_scale: float = 1.0) -> list[tuple[int, int]]:
    return [
        clamp_pt(cx + math.cos(ang + i * 2 * math.pi / sides) * r, cy + math.sin(ang + i * 2 * math.pi / sides) * r * ry_scale)
        for i in range(sides)
    ]


def build_demo(out_path: Path, seconds: int = 20) -> None:
    frames = seconds * FPS
    spr_words = [
        (0x0000, 0x07e0), (0x0000, 0x1ff8), (0x07e0, 0x381c), (0x1ff8, 0x6006),
        (0x3ffc, 0x4002), (0x7ffe, 0x8f01), (0x7ffe, 0x9f81), (0xffff, 0x3fc0),
        (0xffff, 0x3fc0), (0x7ffe, 0x9f81), (0x7ffe, 0x8f01), (0x3ffc, 0x4002),
        (0x1ff8, 0x6006), (0x07e0, 0x381c), (0x0000, 0x1ff8), (0x0000, 0x07e0),
    ]
    spr_blob = b"".join(struct.pack(">HH", a, b) for a, b in spr_words)

    stream = bytearray()
    prev_act = -1

    for f in range(frames):
        t = f / FPS
        act = min(3, int(t / (seconds / 4.0)))
        ops = bytearray()

        if f == 0:
            ops.extend(struct.pack(">h3H", -5, 0x0FF0, 0x0F60, 0x0FFF))
            ops.extend(spr_blob)

        if act != prev_act:
            # 24-bitowa paleta pierwszego planu per akt (COLOR0..3)
            pals = [
                (16, 4, 24,  255, 72, 130,  255, 224, 96,   255, 255, 255),
                (12, 8, 36,  48, 224, 255,  255, 68, 150,   255, 242, 128),
                (8, 16, 28,  100, 255, 190, 255, 110, 235,  255, 250, 140),
                (10, 18, 42, 80, 240, 255,  255, 190, 120,  255, 255, 255),
            ]
            ops.extend(struct.pack(">h12B", -6, *pals[act]))
            prev_act = act

        # Dynamiczny 60-paskowy gradient Coppera co klatke (0% bitplanow!)
        ops.extend(struct.pack(">h60H", -3, *copper_rainbow_grad(t * 2.0, act)))

        # Latajace sprzetowe slonce / orb SPR0 (4 B na klatke!)
        sx = int(288 + 110 * math.cos(t * 1.9))
        sy = int(116 + 48 * math.sin(t * 2.6))
        ops.extend(struct.pack(">hHH", -4, sx, sy))

        # Wektory V64C specyficzne dla kazdego z 4 aktow
        if act == 0:
            # Akt 1: koncentryczne obracajace sie romby (hold dla Altair - Fluke!)
            for k in range(5):
                r = 35 + ((k * 48 + f * 3) % 240)
                ang = t * 1.2 + k * 0.28
                ops.extend(enc_poly_v64c(0 if (k % 2 == 0) else 2, rotated_poly(320, 240, r, 4, ang)))
        elif act == 1:
            # Akt 2: pasy + gwiazda i horyzont synthwave
            ops.extend(enc_poly_v64c(0, [(20, 20), (620, 20), (620, 460), (20, 460)]))
            ops.extend(enc_poly_v64c(0, [(32, 32), (608, 32), (608, 448), (32, 448)]))
            for k in range(4):
                yy = 290 + k * 42
                ops.extend(enc_poly_v64c(2, [(40, yy), (600, yy), (600, yy + 6), (40, yy + 6)]))
            ops.extend(enc_poly_v64c(2, rotated_poly(320, 175, 86, 6, t * 2.2)))
        elif act == 2:
            # Akt 3: tanczace teczowe wstegi / slupki
            for k in range(7):
                cx = 100 + k * 74
                cy = 240 + 85 * math.sin(t * 2.8 + k * 0.7)
                r = 34 + 14 * math.cos(t * 3.1 + k)
                ops.extend(enc_poly_v64c(0 if (k % 2 == 0) else 2, rotated_poly(cx, cy, r, 5, t * 2.0 + k)))
        else:
            # Akt 4: final — obracajacy sie pierścien wielokatow wokol srodka
            for k in range(8):
                a = t * 1.6 + k * (2 * math.pi / 8)
                cx = 320 + math.cos(a) * 145
                cy = 240 + math.sin(a) * 95
                ops.extend(enc_poly_v64c(0 if (k % 2 == 0) else 2, rotated_poly(cx, cy, 38, 4, -a * 2.0)))
            ops.extend(enc_poly_v64c(2, rotated_poly(320, 240, 62 + 12 * math.sin(t * 4), 6, t * 1.5)))

        ops.extend(struct.pack(">h", -1))
        if len(ops) % 2 == 1:
            ops.append(0)
        stream.extend(struct.pack(">H", len(ops)))
        stream.extend(ops)

    data = pack_v64g_lz4(frames, bytes(stream), fps=FPS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(f"OK {out_path}: {len(data):,} B ({len(data)/1024:.1f} KB) | {frames} kl. ({seconds}s @ {FPS} FPS) | {len(data)/frames:.1f} B/kl.")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/fluke_aga.v64")
    build_demo(target)
