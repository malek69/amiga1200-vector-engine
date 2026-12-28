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
from v64c_to_v64l import extract_lz4_blocks_from_frame

XVD_END = 0
XVD_PAL4 = 1
XVD_CLEAR = 2
XVD_AXV_PLANE = 3
XVD_VEC = 4
XVD_RECT = 5
XVD_WORM = 6
XVD_BPLCON = 7
XVD_PAL_ENTRY = 8
UMF_VQ_LOAD = 9
UMF_GMC = 10
UMF_VEC_C = 11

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


def op_vec_c(op: int, pts: list[tuple[int, int]]) -> bytes:
    """Wielokat z kompresja delta int8 (esc $80 = pelny i16), wyrownany do slowa."""
    clamped = [(max(0, min(W - 1, int(x))), max(0, min(H - 1, int(y)))) for x, y in pts]
    out = bytearray(struct.pack(">3H", UMF_VEC_C, op, len(clamped)))
    if not clamped:
        return bytes(out)
    px, py = clamped[0]
    out.extend(struct.pack(">2h", px, py))
    for x, y in clamped[1:]:
        dx = x - px
        dy = y - py
        if -127 <= dx <= 127 and -128 <= dy <= 127:
            out.append(dx & 0xFF)
            out.append(dy & 0xFF)
        else:
            out.append(0x80)
            out.extend(struct.pack(">2h", x, y))
        px, py = x, y
    if len(out) % 2 == 1:
        out.append(0)
    return bytes(out)


def pack_umfl(frames: int, payload_stream: bytes, audio_hz: int = 0, flags: int = 0) -> bytes:
    """Pakuje strumien ramek UMF2 w bloki LZ4 zgodne z ensure_bytes() w UNI_PLAY."""
    out = bytearray(struct.pack(">4sIII", b"UMFL", frames, audio_hz, flags))
    chunk_sz = 65536
    for pos in range(0, len(payload_stream), chunk_sz):
        chunk = payload_stream[pos : pos + chunk_sz]
        lz_frame = subprocess.check_output(
            ["lz4", "-9", "-B4", "-c"], input=chunk, stderr=subprocess.DEVNULL
        )
        blocks = extract_lz4_blocks_from_frame(lz_frame)
        offset = 0
        for is_raw, bdata in blocks:
            raw_len = len(chunk) - offset if len(blocks) == 1 else min(65536, len(chunk) - offset)
            if is_raw:
                out.extend(struct.pack(">II", 0x80000000 | len(bdata), raw_len))
            else:
                out.extend(struct.pack(">II", len(bdata), raw_len))
            out.extend(bdata)
            offset += raw_len
    out.extend(struct.pack(">II", 0, 0))
    return bytes(out)


def encode_mp4_xvid(src: Path, out_path: Path, start_s: int, seconds: int, fps: int = 25, use_lz4: bool = True) -> None:
    """Koduje MP4 do UMFL (UMF2 + delta int8 UMF_VEC_C + paleta per scena + LZ4 -9)."""
    import cv2
    import numpy as np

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
        raise RuntimeError("Brak klatek w podanym zakresie")

    def compute_pal(frame_bgr: np.ndarray) -> tuple[np.ndarray, list[int]]:
        sm = cv2.resize(frame_bgr, (80, 60), interpolation=cv2.INTER_AREA)
        rgb_sm = cv2.cvtColor(sm, cv2.COLOR_BGR2RGB).reshape(-1, 3).astype(np.float32)
        _, _, centers = cv2.kmeans(
            rgb_sm, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 2.0), 1, cv2.KMEANS_PP_CENTERS
        )
        lum = centers[:, 0] * 0.299 + centers[:, 1] * 0.587 + centers[:, 2] * 0.114
        pal_arr = np.clip(centers[np.argsort(lum)], 0, 255).astype(np.uint8)
        # Jesli klatka ma duzo czarnego tla / letterboxu (>=12%), wymus pal[0] = czysta czern!
        # Zapobiega to jasnym pasom letterboxu i miganiu tla w trybie XOR.
        dark_ratio = float(np.mean(np.max(rgb_sm, axis=1) < 28))
        if dark_ratio >= 0.12:
            pal_arr[0] = np.array([0, 0, 0], dtype=np.uint8)
        return pal_arr, [rgb12(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0) for c in pal_arr]

    stream_chunks: list[bytes] = []
    prev_small = None
    prev_sig = None
    pal = None
    p16 = None
    pal_switches = 0
    skipped = 0

    for i in range(nf):
        arr = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=i * fsz).reshape(H, W, 3)
        sm64 = cv2.resize(arr, (64, 48), interpolation=cv2.INTER_AREA)

        # Pomijaj tylko naprawde identyczne klatki (0 bajtow payloadu!)
        if prev_small is not None and float(np.mean(np.abs(sm64.astype(np.int16) - prev_small.astype(np.int16)))) < 0.4:
            stream_chunks.append(struct.pack(">H", 0))
            skipped += 1
            continue

        # Wykryj zmiane sceny -> nowa paleta K-means 4 kolory RGB12!
        scene_cut = prev_small is None or float(np.mean(np.abs(sm64.astype(np.int16) - prev_small.astype(np.int16)))) > 30.0
        ops: list[bytes] = []
        if i == 0:
            ops.append(op_bplcon(BPLCON_2BPL))
        if scene_cut:
            pal, pal12 = compute_pal(arr)
            p16 = pal.astype(np.int16)
            ops.append(op_pal4(*pal12))
            pal_switches += 1
        prev_small = sm64

        rgb = cv2.cvtColor(arr, cv2.COLOR_BGR2RGB).astype(np.int16)
        idx = np.argmin(np.sum((rgb[:, :, None, :] - p16[None, None, :, :]) ** 2, axis=3), axis=2).astype(np.uint8)
        # Lekkie otwarcie morfologiczne usuwa pojedynczy szum H.264 przed wektoryzacja XOR
        k3 = np.ones((3, 3), dtype=np.uint8)
        m1 = cv2.morphologyEx(((idx & 1) * 255).astype(np.uint8), cv2.MORPH_OPEN, k3)
        m2 = cv2.morphologyEx((((idx >> 1) & 1) * 255).astype(np.uint8), cv2.MORPH_OPEN, k3)

        ops.append(op_clear())
        for plane_op, mask in ((0, m1), (2, m2)):
            # Wyzeruj ramke 1px — kazdy kontur jest domkniety wewnatrz ekranu,
            # wiec wypelniacz scanline XOR nigdy nie odwraca parzystosci linii!
            mask[0, :] = 0
            mask[-1, :] = 0
            mask[:, 0] = 0
            mask[:, -1] = 0
            cnts, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) < 32.0:
                    continue
                ap = cv2.approxPolyDP(c, 1.8, True)
                if len(ap) >= 3:
                    pts = [(int(p[0][0]), int(p[0][1])) for p in ap]
                    ops.append(op_vec_c(plane_op, pts))

        ops.append(op_end())
        payload = b"".join(ops)
        if len(payload) >= 65536:
            stream_chunks.append(struct.pack(">H", 0))
            skipped += 1
            continue
        stream_chunks.append(struct.pack(">H", len(payload)))
        stream_chunks.append(payload)

    raw_stream = b"".join(stream_chunks)
    flags = 0x08 if fps == 25 else 0
    if use_lz4:
        data = pack_umfl(nf, raw_stream, flags=flags)
    else:
        data = struct.pack(">4sIII", b"UMF2", nf, 0, flags) + raw_stream

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    tag = "UMFL (LZ4 -9)" if use_lz4 else "UMF2 (raw)"
    print(
        f"Zapisano {out_path} [{tag}]: {len(data):,} B ({len(data)/1e6:.2f} MB) "
        f"| raw={len(raw_stream)/1e6:.2f} MB | {nf} kl. (skip={skipped}, pal={pal_switches}) "
        f"| {len(data)/nf:.1f} B/kl."
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Zunifikowany koder UMF2/UMFL (Universal Modular Frame v2 AGA)")
    ap.add_argument("--demo", action="store_true", help="Generuj showcase wszystkich modulow UMF2")
    ap.add_argument("--frames", type=int, default=200)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--seconds", type=int, default=0, help="0 = caly film")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--no-lz4", action="store_true")
    ap.add_argument("args", nargs="+", help="[input.mp4] output.v64")
    a = ap.parse_args()
    if a.demo:
        build_xvid_demo(Path(a.args[0]), a.frames)
    else:
        encode_mp4_xvid(Path(a.args[0]), Path(a.args[1]), a.start, a.seconds, a.fps, not a.no_lz4)


if __name__ == "__main__":
    main()
