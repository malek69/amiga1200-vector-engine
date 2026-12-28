#!/usr/bin/env python3
"""Koder AGA-First V64G dla UNI_PLAY (640x480 @ 25/50 FPS).

Wykorzystuje natywnie uklady Amigi AGA:
  1. COPPER (op = -3): 60-paskowy gradient COLOR0 co 8 linii (120 B/kl., 0% bitplanow!)
  2. BITPLANY (2 bpl, V64C delta int8 + LZ4 -9): tylko pierwszy plan po odjeciu tla Coppera!
  3. PALETA (op = -2): 3 zywe kolory pierwszego planu (COLOR1..COLOR3) dobierane przez K-means!

Uzycie:
  python3 tools/encode_v64g.py input.mp4 out.v64 [--start S] [--seconds N] [--fps 25]
"""

import argparse
import struct
import subprocess
from pathlib import Path

import cv2
import numpy as np

from extract_aga_layers import STRIPS, H, W, extract_copper_gradient
from v64c_to_v64l import extract_lz4_blocks_from_frame

OP_END = -1
OP_PAL4 = -2
OP_GRAD = -3


def rgb_to_12(c: np.ndarray) -> int:
    r = max(0, min(15, int(round(float(c[0]) / 17.0))))
    g = max(0, min(15, int(round(float(c[1]) / 17.0))))
    b = max(0, min(15, int(round(float(c[2]) / 17.0))))
    return (r << 8) | (g << 4) | b


def enc_poly_v64c(op: int, pts: list[tuple[int, int]]) -> bytes:
    """Koduje wielokat w formacie V64C (delta int8, esc $80 = pelny i16)."""
    out = bytearray(struct.pack(">hH", op, len(pts)))
    if not pts:
        return bytes(out)
    px, py = pts[0]
    out.extend(struct.pack(">2h", px, py))
    for x, y in pts[1:]:
        dx, dy = x - px, y - py
        if -127 <= dx <= 127 and -128 <= dy <= 127:
            out.append(dx & 0xFF)
            out.append(dy & 0xFF)
        else:
            out.append(0x80)
            out.extend(struct.pack(">2h", x, y))
        px, py = x, y
    return bytes(out)


def pack_v64g_lz4(frames: int, raw_stream: bytes, audio_hz: int = 0, fps: int = 25) -> bytes:
    """Pakuje strumien V64G w chunki LZ4 -9 zgodne z ensure_bytes() w UNI_PLAY."""
    flags = 0x08 if fps == 25 else 0
    out = bytearray(struct.pack(">4sIII", b"V64G", frames, audio_hz, flags))
    chunk_sz = 65536
    for pos in range(0, len(raw_stream), chunk_sz):
        chunk = raw_stream[pos : pos + chunk_sz]
        lz_frame = subprocess.check_output(
            ["lz4", "-9", "-B4", "-c"], input=chunk, stderr=subprocess.DEVNULL
        )
        blocks = extract_lz4_blocks_from_frame(lz_frame)
        offset = 0
        for is_raw, bdata in blocks:
            raw_len = len(chunk) - offset if len(blocks) == 1 else min(65536, len(chunk) - offset)
            hdr = (0x80000000 | len(bdata)) if is_raw else len(bdata)
            out.extend(struct.pack(">II", hdr, raw_len))
            out.extend(bdata)
            offset += raw_len
    out.extend(struct.pack(">II", 0, 0))
    return bytes(out)


def encode_v64g(src: Path, out_path: Path, start_s: int, seconds: int, fps: int, fg_thr: int) -> None:
    cmd = [
        "ffmpeg", "-v", "error", "-ss", str(start_s),
        *(["-t", str(seconds)] if seconds > 0 else []),
        "-i", str(src),
        "-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.check_output(cmd)
    fsz = W * H * 3
    nf = len(raw) // fsz
    if nf == 0:
        raise RuntimeError("Brak klatek")

    stream = bytearray()
    prev_small = None
    prev_grad = None
    k3 = np.ones((3, 3), dtype=np.uint8)
    first_pal = struct.pack(">4H", 0x0000, 0x0EEE, 0x0F48, 0x0FF6)
    skipped = grad_updates = 0

    for i in range(nf):
        orig = np.frombuffer(raw, dtype=np.uint8, count=fsz, offset=i * fsz).reshape(H, W, 3)
        sm = cv2.resize(orig, (64, 48), interpolation=cv2.INTER_AREA)

        if prev_small is not None and float(np.mean(np.abs(sm.astype(np.int16) - prev_small.astype(np.int16)))) < 0.5:
            stream.extend(struct.pack(">H", 0))
            skipped += 1
            continue
        prev_small = sm

        # 1. Wyciagnij gradient Coppera COLOR0 (60 paskow = 120 B)
        grad12, bg = extract_copper_gradient(orig)
        ops = bytearray()
        if i == 0:
            ops.extend(struct.pack(">h", OP_PAL4))
            ops.extend(first_pal)

        if prev_grad is None or grad12 != prev_grad:
            ops.extend(struct.pack(">h", OP_GRAD))
            ops.extend(struct.pack(f">{STRIPS}H", *grad12))
            prev_grad = grad12
            grad_updates += 1

        # 2. Oddziel pierwszy plan od gradientu Coppera -> lekki blur usuwa pojedynczy szum siatki!
        smooth = cv2.GaussianBlur(orig, (5, 5), 0)
        diff = np.linalg.norm(smooth.astype(np.float32) - bg.astype(np.float32), axis=2)
        fg_bool = diff > fg_thr

        # Jesli jest wystarczajaco duzo pikseli pierwszego planu, dobierz 3 kolory K-means
        fg_pixels = orig[fg_bool]
        m1 = np.zeros((H, W), dtype=np.uint8)
        m2 = np.zeros((H, W), dtype=np.uint8)
        if len(fg_pixels) >= 120:
            sample = fg_pixels[:: max(1, len(fg_pixels) // 2000)].astype(np.float32)
            if len(sample) >= 6:
                _, _, ctr = cv2.kmeans(
                    sample, 3, None,
                    (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 8, 2.0),
                    1, cv2.KMEANS_PP_CENTERS,
                )
                ctr = ctr[np.argsort(ctr[:, 0] * 0.299 + ctr[:, 1] * 0.587 + ctr[:, 2] * 0.114)]
                c12 = [rgb_to_12(c) for c in ctr]
                ops.extend(struct.pack(">h4H", OP_PAL4, grad12[0], c12[0], c12[1], c12[2]))
                # Przypisz kazdy piksel FG do jednego z 3 kolorow (1, 2 lub 3!)
                c16 = ctr.astype(np.int16)
                d_fg = np.sum((fg_pixels.astype(np.int16)[:, None, :] - c16[None, :, :]) ** 2, axis=2)
                cls = (np.argmin(d_fg, axis=1) + 1).astype(np.uint8)  # 1..3
                full_cls = np.zeros((H, W), dtype=np.uint8)
                full_cls[fg_bool] = cls
                m1 = cv2.morphologyEx(((full_cls & 1) * 255).astype(np.uint8), cv2.MORPH_OPEN, k3)
                m2 = cv2.morphologyEx((((full_cls >> 1) & 1) * 255).astype(np.uint8), cv2.MORPH_OPEN, k3)

        # 3. Wektory V64C (RETR_EXTERNAL = czyste, domkniete ksztalty bez samoprzeciec XOR!)
        for plane_op, mask in ((0, m1), (2, m2)):
            mask[0, :] = 0
            mask[-1, :] = 0
            mask[:, 0] = 0
            mask[:, -1] = 0
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) < 160.0:
                    continue
                ap = cv2.approxPolyDP(c, 2.5, True)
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
        f"OK V64G: {out_path} ({len(data)/1e6:.2f} MB | raw={len(stream)/1e6:.2f} MB | "
        f"{nf} kl., skip={skipped}, grad_upd={grad_updates}, {len(data)/nf:.1f} B/kl.)"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Koder AGA-First V64G (Copper gradient + 2 bpl V64C + LZ4-9)")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--seconds", type=int, default=0)
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--thr", type=int, default=42)
    a = ap.parse_args()
    encode_v64g(a.input, a.output, a.start, a.seconds, a.fps, a.thr)


if __name__ == "__main__":
    main()
