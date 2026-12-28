#!/usr/bin/env python3
"""
build_r32_movie.py - Konwertuje wideo do formatu R32L (320x200 @ 25 FPS,
5 bitplanow PLANAR = 32 kolory 24-bit AGA, LZ4-kompresowane prosto do Chip RAM!).

Format .r32:
  [0..3]   'R32L'
  [4..7]   frame_count (u32 BE)
  [8..11]  audio_hz    (u32 BE) = 14075
  [12..15] flags       (u32 BE) = 0
  Dla kazdej klatki:
    comp_sz.u32 BE (0 = identyczna jak poprzednia; bit 31 = RAW 40000 B;
                    bit 30 = ma nowa palete 64 B RGB12 zaraz po naglowku!)
    [jesli bit 30]: 32 * uint16 BE (RGB12 AGA)
    comp_sz bajtow czystego bloku LZ4 -> 40000 B planar (5 x 8000 B: bpl0..bpl4)
"""
import os, struct, subprocess, sys
import cv2
import numpy as np
from PIL import Image

W, H = 320, 200
BPL_SZ = (W // 8) * H  # 8000 B na bitplan
RAW_SZ = BPL_SZ * 5    # 40000 B na klatke

def lz4_block(data):
    fr = subprocess.check_output(["lz4", "-9", "-B4", "-c"], input=data, stderr=subprocess.DEVNULL)
    assert fr[:4] == b"\x04\x22\x4d\x18"
    flg = fr[4]
    pos = 6 + (8 if (flg & 0x08) else 0) + 1
    bsz = struct.unpack("<I", fr[pos:pos+4])[0]; pos += 4
    return bool(bsz & 0x80000000), fr[pos:pos+(bsz & 0x7fffffff)]

def rgb_to_aga12(r, g, b):
    return ((int(r) >> 4) << 8) | ((int(g) >> 4) << 4) | (int(b) >> 4)

def idx_to_planar5(idx):
    """Konwertuje tablice (200, 320) indeksow 0..31 do 5 bitplanow (40000 B)."""
    # idx reshape -> (200, 40, 8)
    bits = idx.reshape(H, W // 8, 8)
    planes = bytearray()
    for p in range(5):
        bp = ((bits >> p) & 1).astype(np.uint8)
        packed = np.packbits(bp, axis=2).reshape(-1)
        planes += packed.tobytes()
    assert len(planes) == RAW_SZ
    return bytes(planes)

def convert(video, out_base, fps=25, max_sec=None):
    out_r32 = out_base + ".r32"
    out_pcm = out_base + ".pcm"
    # 1. Audio 14075 Hz
    if not os.path.exists(out_pcm):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", video]
        if max_sec: cmd += ["-t", str(max_sec)]
        cmd += ["-vn", "-af", "highpass=f=35,lowpass=f=6500,alimiter=limit=0.88,aresample=14075:resampler=soxr,volume=0.85",
                "-f", "s8", "-ac", "1", "-ar", "14075", out_pcm]
        subprocess.run(cmd, check=True)

    # 2. Wideo -> 320x200 @ 25 FPS
    cmd = ["ffmpeg", "-v", "error", "-i", video]
    if max_sec: cmd += ["-t", str(max_sec)]
    cmd += ["-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,fps={fps}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fb = W * H * 3

    frames = []
    prev_rgb = None
    prev_pl = None
    cur_pal = None
    uniq = 0
    n_fr = 0
    total_bytes = 0

    while True:
        raw = proc.stdout.read(fb)
        if len(raw) < fb:
            break
        n_fr += 1
        # Pomin identyczne klatki (lub prawie identyczne - duza oszczednosc w animacji 2D!)
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3))
        if prev_rgb is not None:
            mae = float(np.mean(np.abs(rgb.astype(np.int16) - prev_rgb.astype(np.int16))))
            if mae < 0.9:
                frames.append((0, None, b""))
                continue
        prev_rgb = rgb

        # Kwantyzacja do 32 kolorow (FASTOCTREE zachowuje male kolorowe detale jak twarz w nocy!)
        im = Image.fromarray(rgb)
        qim = im.quantize(colors=32, method=Image.FASTOCTREE, dither=Image.NONE)
        pal_raw = qim.getpalette()[:96]
        pal12 = tuple(rgb_to_aga12(pal_raw[i*3], pal_raw[i*3+1], pal_raw[i*3+2]) for i in range(32))
        idx = np.array(qim, dtype=np.uint8)
        pl = idx_to_planar5(idx)

        if prev_pl is not None and pl == prev_pl and pal12 == cur_pal:
            frames.append((0, None, b""))
            continue

        send_pal = None
        if cur_pal is None or pal12 != cur_pal:
            cur_pal = pal12
            send_pal = pal12

        # Porownaj rozmiar pelnej klatki LZ4 vs XOR-delta LZ4 (bit 29!)
        is_raw_i, b_i = lz4_block(pl)
        use_xor = False
        best_raw, best_data = is_raw_i, b_i
        if prev_pl is not None and send_pal is None:
            xp = (np.frombuffer(pl, dtype=np.uint8) ^ np.frombuffer(prev_pl, dtype=np.uint8)).tobytes()
            is_raw_p, b_p = lz4_block(xp)
            if (not is_raw_p) and len(b_p) + 16 < len(best_data):
                use_xor = True
                best_raw = False
                best_data = b_p

        prev_pl = pl
        if best_raw or len(best_data) >= len(pl):
            flag = 0x80000000 | len(pl)
            bdata = pl
        else:
            flag = len(best_data)
            if use_xor:
                flag |= 0x20000000
            bdata = best_data
        if send_pal is not None:
            flag |= 0x40000000
        frames.append((flag, send_pal, bdata))
        total_bytes += 4 + (64 if send_pal else 0) + len(bdata)
        uniq += 1
        if n_fr % 500 == 0:
            print(f"    {n_fr} kl. (uniq={uniq}, rozmiar={total_bytes/1024/1024:.2f} MB)...", flush=True)
    proc.wait()

    with open(out_r32, "wb") as f:
        f.write(struct.pack(">4sIII", b"R32L", n_fr, 14075, 0))
        for flag, spal, bdata in frames:
            f.write(struct.pack(">I", flag))
            if spal is not None:
                f.write(struct.pack(">32H", *spal))
            if bdata:
                f.write(bdata)
    sz = os.path.getsize(out_r32)
    print(f"DONE {out_r32}: {n_fr} kl. ({n_fr/fps:.1f}s), uniq={uniq}, plik={sz/1024/1024:.2f} MB ({sz/max(n_fr/fps,1)/1024:.1f} KB/s)")

if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
