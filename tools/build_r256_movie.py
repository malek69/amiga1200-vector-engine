#!/usr/bin/env python3
"""Konwerter wideo -> R256 (640x480 @ 25 FPS, 8 bitplanow = 256 kol. 24-bit AGA).

Format .r32 (wykrywany po magic 'R256' w UNI_PLAY):
  [0..3]   'R256'
  [4..7]   frame_count (u32 BE)
  [8..11]  audio_hz    (u32 BE) = 14075
  [12..15] flags       (u32 BE) = 0
  Dla kazdej klatki:
    f_flag.u32 BE:
      0        = identyczna jak poprzednia
      bit 31   = RAW 307200 B (bez LZ4)
      bit 30   = ma nowa palete 1024 B (256 x [0, R, G, B]) zaraz po naglowku
      bit 29   = XOR delta wzgledem poprzedniej klatki (skompresowane LZ4)
    [jesli bit 30]: 256 * 4 B (0x00, R, G, B)
    comp_sz bajtow czystego bloku LZ4 (lub 307200 B jesli bit 31)
"""
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image

W, H = 640, 480
BPL_SZ = (W // 8) * H  # 38400 B na bitplan
RAW_SZ = BPL_SZ * 8    # 307200 B na klatke
AUDIO_HZ = 14075


def lz4_block(data: bytes) -> tuple[bool, bytes]:
    fr = subprocess.check_output(["lz4", "-9", "-B4", "-c"], input=data, stderr=subprocess.DEVNULL)
    assert fr[:4] == b"\x04\x22\x4d\x18"
    flg = fr[4]
    pos = 6 + (8 if (flg & 0x08) else 0) + 1
    bsz = int.from_bytes(fr[pos : pos + 4], "little")
    pos += 4
    is_raw = bool(bsz & 0x80000000)
    blen = bsz & 0x7FFFFFFF
    return is_raw, fr[pos : pos + blen]


def convert(src_mp4: str, out_path: str, fps: int = 25, start_s: int = 0, seconds: int = 0) -> None:
    if not out_path.endswith(".r32"):
        out_path += ".r32"

    cmd = [
        "ffmpeg", "-v", "error", "-ss", str(start_s),
        *(["-t", str(seconds)] if seconds > 0 else []),
        "-i", src_mp4,
        "-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fsz = W * H * 3

    frames_data: list[bytes] = []
    prev_planar: bytes | None = None
    prev_pal_img: Image.Image | None = None
    prev_thumb: np.ndarray | None = None
    n_frames = n_uniq = n_xor = n_pal = 0

    try:
        while True:
            raw = proc.stdout.read(fsz)
            if len(raw) < fsz:
                break
            arr = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3)
            thumb = cv2.resize(arr, (64, 40), interpolation=cv2.INTER_AREA)

            if prev_thumb is not None:
                mean_d = float(np.mean(np.abs(thumb.astype(np.int16) - prev_thumb.astype(np.int16))))
            else:
                mean_d = 999.0

            # Identyczna klatka
            if prev_planar is not None and mean_d < 0.35:
                frames_data.append((0).to_bytes(4, "big"))
                n_frames += 1
                continue

            # Zamrazanie palety 256 kol. per scena (niski prog 8.0 = wierna tecza!)
            need_pal = prev_pal_img is None or mean_d >= 8.0
            im = Image.fromarray(arr)
            if need_pal:
                qim = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
                pal_rgb = qim.getpalette()[: 256 * 3]
                pal_rgb += [0] * (256 * 3 - len(pal_rgb))
                pal_bytes = bytearray(1024)
                for i in range(256):
                    pal_bytes[i * 4 + 1] = pal_rgb[i * 3]
                    pal_bytes[i * 4 + 2] = pal_rgb[i * 3 + 1]
                    pal_bytes[i * 4 + 3] = pal_rgb[i * 3 + 2]
                prev_pal_img = qim
                n_pal += 1
            else:
                qim = im.quantize(palette=prev_pal_img, dither=Image.Dither.NONE)
                pal_bytes = None

            idx = np.array(qim, dtype=np.uint8)
            planar = b"".join(np.packbits((idx >> b) & 1, axis=1).tobytes() for b in range(8))

            # Porownaj LZ4(I-frame) vs LZ4(XOR-delta)
            is_raw_i, blk_i = lz4_block(planar)
            best_flag = (0x80000000 if is_raw_i else 0) | len(blk_i)
            best_blk = blk_i

            if prev_planar is not None and not need_pal:
                xp = np.bitwise_xor(
                    np.frombuffer(planar, dtype=np.uint8),
                    np.frombuffer(prev_planar, dtype=np.uint8),
                ).tobytes()
                is_raw_p, blk_p = lz4_block(xp)
                if not is_raw_p and len(blk_p) < len(best_blk):
                    best_flag = 0x20000000 | len(blk_p)
                    best_blk = blk_p
                    n_xor += 1

            if pal_bytes is not None:
                best_flag |= 0x40000000

            entry = best_flag.to_bytes(4, "big") + (bytes(pal_bytes) if pal_bytes is not None else b"") + best_blk
            frames_data.append(entry)
            prev_planar = planar
            prev_thumb = thumb
            n_frames += 1
            n_uniq += 1

            if n_frames % 500 == 0:
                cur_mb = sum(len(x) for x in frames_data) / (1024 * 1024)
                print(f"    {n_frames} kl. (uniq={n_uniq}, xor={n_xor}, pal={n_pal}, rozmiar={cur_mb:.2f} MB)...", flush=True)
    finally:
        proc.stdout.close()
        proc.wait()

    hdr = b"R256" + n_frames.to_bytes(4, "big") + AUDIO_HZ.to_bytes(4, "big") + (0).to_bytes(4, "big")
    out_bytes = hdr + b"".join(frames_data)
    with open(out_path, "wb") as f:
        f.write(out_bytes)
    mb = len(out_bytes) / (1024 * 1024)
    print(f"DONE {out_path}: {n_frames} kl. ({n_frames/fps:.1f}s), uniq={n_uniq}, xor={n_xor}, pal={n_pal}, plik={mb:.2f} MB")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--seconds", type=int, default=0)
    a = ap.parse_args()
    convert(a.src, a.out, a.fps, a.start, a.seconds)
