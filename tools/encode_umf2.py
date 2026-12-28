#!/usr/bin/env python3
"""Zunifikowany koder UMF2 (Universal Modular Frame v2) dla UNI_PLAY — AGA 640x480 @ 50 FPS.

Laczy wszystkie moduly w jednej klatce (opcode'y u16 BE):
  0 = XVD_END        ()
  1 = XVD_PAL4       (c0, c1, c2, c3 — RGB12)
  2 = XVD_CLEAR      ()
  3 = XVD_AXV_PLANE  (plane 0/1 + makrobloki 16x16 RLE / MV 1 px)
  4 = XVD_VEC        (op, cnt, x0, y0, ... — wielokat XOR)
  5 = XVD_RECT       (op, x1, y1, x2, y2 — prostokat XOR)
  6 = XVD_WORM       (op, x, y, dx, dy, steps, size — proceduralny robaczek)
  7 = XVD_BPLCON     (wartosc BPLCON0: $9205 = 1 bpl / $a205 = 2 bpl)
  8 = XVD_PAL_ENTRY  (idx 0..3, rgb12)

Tryby:
  python3 tools/encode_xvid.py --demo out.v64
  python3 tools/encode_xvid.py input.mp4 out.v64 [--seconds 15] [--start 30]
"""

import argparse
import math
import struct
import subprocess
from pathlib import Path

from encode_axv import (
    BH,
    BW,
    H,
    STRIDE,
    W,
    draw_rect_plane,
    encode_plane_idx,
    star_poly,
)

XVD_END = 0
XVD_PAL4 = 1
XVD_CLEAR = 2
XVD_AXV_PLANE = 3
XVD_VEC = 4
XVD_RECT = 5
XVD_WORM = 6
XVD_BPLCON = 7
XVD_PAL_ENTRY = 8

BPLCON_1BPL = 0x9205
BPLCON_2BPL = 0xA205


def op_pal4(c0: int, c1: int, c2: int, c3: int) -> bytes:
    return struct.pack(">5H", XVD_PAL4, c0 & 0x0FFF, c1 & 0x0FFF, c2 & 0x0FFF, c3 & 0x0FFF)


def op_bplcon(val: int) -> bytes:
    return struct.pack(">2H", XVD_BPLCON, val & 0xFFFF)


def op_rect(op: int, x1: int, y1: int, x2: int, y2: int) -> bytes:
    x1 = max(0, min(W - 1, int(x1)))
    y1 = max(0, min(H - 1, int(y1)))
    x2 = max(0, min(W - 1, int(x2)))
    y2 = max(0, min(H - 1, int(y2)))
    return struct.pack(">6H", XVD_RECT, op, x1, y1, x2, y2)


def op_vec(op: int, pts: list[tuple[int, int]]) -> bytes:
    out = [struct.pack(">3H", XVD_VEC, op, len(pts))]
    for x, y in pts:
        out.append(struct.pack(">2h", max(0, min(W - 1, int(x))), max(0, min(H - 1, int(y)))))
    return b"".join(out)


def op_worm(op: int, x: int, y: int, dx: int, dy: int, steps: int, size: int) -> bytes:
    return struct.pack(">8h", XVD_WORM, int(op), int(x), int(y), int(dx), int(dy), int(steps), int(size))


def op_clear() -> bytes:
    return struct.pack(">H", XVD_CLEAR)


def op_end() -> bytes:
    return struct.pack(">H", XVD_END)


def rgb12(r: float, g: float, b: float) -> int:
    return (
        (max(0, min(15, int(round(r * 15)))) << 8)
        | (max(0, min(15, int(round(g * 15)))) << 4)
        | max(0, min(15, int(round(b * 15))))
    )


def build_xvid_demo(out_path: Path, frames: int = 200) -> None:
    """Pokaz wszystkich modulow XVD1 razem w jednej klatce 640x480 @ 50 FPS!

    - bpl1: scrollowane tlo przez XVD_AXV_PLANE (MV +2, +1 px/klatke!)
    - bpl2: czyste obiekty XOR (XVD_RECT + XVD_VEC + XVD_WORM) — zero sladow w ref!
    - Copper: dynamiczna paleta XVD_PAL4 + XVD_BPLCON
    """
    ref1 = bytearray(STRIDE * H)
    ref2 = bytearray(STRIDE * H)
    zero2 = bytearray(STRIDE * H)

    tile = bytearray(STRIDE * H)
    for y in range(0, H, 64):
        for x in range(0, W, 64):
            draw_rect_plane(tile, x + 12, y + 12, x + 28, y + 28)

    chunks = [struct.pack(">4sIII", b"UMF2", frames, 0, 0)]

    for f in range(frames):
        t = f / 50.0
        cur1 = bytearray(STRIDE * H)

        sx = (f * 2) % 64
        sy = (f * 1) % 64
        for y in range(H):
            sr = ((y + sy) % H) * STRIDE
            dr = y * STRIDE
            bsh = sx >> 3
            ish = sx & 7
            for bx in range(STRIDE):
                b0 = tile[sr + ((bx + bsh) % STRIDE)]
                b1 = tile[sr + ((bx + bsh + 1) % STRIDE)]
                cur1[dr + bx] = ((b0 << ish) | (b1 >> (8 - ish))) & 0xFF

        ops: list[bytes] = []
        if f == 0:
            ops.append(op_bplcon(BPLCON_2BPL))
        c0 = rgb12(0.03, 0.04, 0.14 + 0.06 * math.sin(t * 1.4))
        c1 = rgb12(0.15, 0.65, 0.95)
        c2 = rgb12(1.0, 0.22 + 0.15 * math.sin(t * 1.8), 0.12)
        c3 = rgb12(1.0, 0.95, 0.45)
        ops.append(op_pal4(c0, c1, c2, c3))

        # 1. Tlo na bpl1 z kompensacja ruchu MV(+2, +1)!
        ops.append(encode_plane_idx(0, cur1, ref1, [(2, 1), (-2, -1), (0, 0)]))
        # 2. Wyczysc bpl2 tanio przez XVD_AXV_PLANE (same FILL_ZERO -> kilka bajtow!)
        ops.append(encode_plane_idx(1, zero2, ref2, []))

        # 3. Warstwa wektorowa + ramka + robaczki na bpl2 (XOR -> zloto na przecieciu z bpl1!)
        ops.append(op_rect(2, 18, 18, 622, 34))
        ops.append(op_rect(2, 18, 446, 622, 462))

        cx = 320 + 110 * math.cos(t * 1.6)
        cy = 240 + 60 * math.sin(t * 2.2)
        ops.append(op_vec(2, star_poly(cx, cy, 98, 40, t * 2.6, spikes=6)))

        wx = 56 + int(32 * math.sin(t * 2.4))
        ops.append(op_worm(2, wx, 52, 40, 0, 13, 18))
        wx2 = 56 + int(32 * math.cos(t * 2.4))
        ops.append(op_worm(2, wx2, 410, 40, 0, 13, 18))

        ops.append(op_end())
        payload = b"".join(ops)
        assert len(payload) < 65536
        chunks.append(struct.pack(">H", len(payload)))
        chunks.append(payload)

        ref1 = cur1
        # Uwaga: bpl2 w Amiga ref zawiera narysowane wektory, wiec nastepna klatka
        # czysci go przez XVD_AXV_PLANE (uzywamy FILL_ZERO zamiast SKIP!)
        ref2 = bytearray([0xAA] * (STRIDE * H))

    data = b"".join(chunks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    raw_sz = frames * STRIDE * H * 2
    print(f"Zapisano {out_path} ({len(data):,} B vs {raw_sz:,} B RAW = {raw_sz/len(data):.1f}x kompresja)")
    print(f"  Klatki: {frames} @ 50 FPS ({len(data)/frames:.1f} B/klatke)")


def encode_mp4_xvid(src: Path, out_path: Path, start_s: int, seconds: int, fps: int = 25) -> None:
    """Koduje fragment MP4 do XVD1 (640x480, 2 bpl, K-means PAL4 + RDO: SKIP/VEC/AXV)."""
    import cv2
    import numpy as np

    cmd = [
        "ffmpeg", "-v", "error", "-ss", str(start_s), "-t", str(seconds),
        "-i", str(src),
        "-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-",
    ]
    raw = subprocess.check_output(cmd)
    fsz = W * H * 3
    nf = len(raw) // fsz
    if nf == 0:
        raise RuntimeError("Brak klatek w podanym zakresie")

    # Paleta K-means 4 kolory dla sceny
    mid = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=(nf // 2) * fsz).reshape(H, W, 3)
    sm = cv2.resize(mid, (80, 60), interpolation=cv2.INTER_AREA)
    rgb_sm = cv2.cvtColor(sm, cv2.COLOR_BGR2RGB).reshape(-1, 3).astype(np.float32)
    _, _, centers = cv2.kmeans(
        rgb_sm, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 2.0), 1, cv2.KMEANS_PP_CENTERS
    )
    lum = centers[:, 0] * 0.299 + centers[:, 1] * 0.587 + centers[:, 2] * 0.114
    pal = np.clip(centers[np.argsort(lum)], 0, 255).astype(np.uint8)
    pal12 = [rgb12(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0) for c in pal]

    chunks = [struct.pack(">4sIII", b"UMF2", nf, 0, 0)]
    ref1 = bytearray(STRIDE * H)
    ref2 = bytearray(STRIDE * H)
    p16 = pal.astype(np.int16)

    for i in range(nf):
        arr = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=i * fsz).reshape(H, W, 3)
        rgb = cv2.cvtColor(arr, cv2.COLOR_BGR2RGB).astype(np.int16)
        idx = np.argmin(np.sum((rgb[:, :, None, :] - p16[None, None, :, :]) ** 2, axis=3), axis=2).astype(np.uint8)
        m1 = ((idx & 1) * 255).astype(np.uint8)
        m2 = (((idx >> 1) & 1) * 255).astype(np.uint8)

        ops: list[bytes] = []
        if i == 0:
            ops.append(op_bplcon(BPLCON_2BPL))
            ops.append(op_pal4(*pal12))
        ops.append(op_clear())

        # Koduj obie plaszczyzny jako wielokaty XVD_VEC (najtansze dla ostrych konturow!)
        for plane_op, mask in ((0, m1), (2, m2)):
            cnts, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) < 28.0:
                    continue
                ap = cv2.approxPolyDP(c, 1.8, True)
                if len(ap) >= 3:
                    pts = [(int(p[0][0]), int(p[0][1])) for p in ap]
                    ops.append(op_vec(plane_op, pts))

        ops.append(op_end())
        payload = b"".join(ops)
        if len(payload) >= 65536:
            # Zabezpieczenie bufora 64KB -> zachowaj poprzednia klatke
            chunks.append(struct.pack(">H", 0))
            continue
        chunks.append(struct.pack(">H", len(payload)))
        chunks.append(payload)

    data = b"".join(chunks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(f"Zapisano {out_path} ({len(data):,} B, {nf} klatek @ {fps} FPS, {len(data)/nf:.1f} B/klatke)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Zunifikowany koder UMF2 (Universal Modular Frame v2 AGA)")
    ap.add_argument("--demo", action="store_true", help="Generuj showcase wszystkich modulow XVD1")
    ap.add_argument("--frames", type=int, default=200)
    ap.add_argument("--start", type=int, default=35)
    ap.add_argument("--seconds", type=int, default=10)
    ap.add_argument("args", nargs="+", help="[input.mp4] output.v64")
    a = ap.parse_args()
    if a.demo:
        build_xvid_demo(Path(a.args[0]), a.frames)
    else:
        encode_mp4_xvid(Path(a.args[0]), Path(a.args[1]), a.start, a.seconds)


if __name__ == "__main__":
    main()
