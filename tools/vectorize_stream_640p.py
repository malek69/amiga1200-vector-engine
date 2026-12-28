#!/usr/bin/env python3
"""
vectorize_stream_640p.py - Wektoryzuje pelne wideo (60fps HD/FHD) do formatu
strumieniowego .v64 (640x480 @ 50 FPS, czyste wielokaty XOR) + .pcm (28150 Hz s8).

Format .v64:
  [0..3]  'V64P'
  [4..7]  frame_count (uint32 BE)
  [8..11] audio_hz    (uint32 BE) = 28150
  [12..15] flags      (uint32 BE) = 0
  Dla kazdej klatki 0..frame_count-1:
    frame_len.u16 BE (0 = identyczna jak poprzednia klatka, bez przerysowania!)
    jesli frame_len > 0: dane wielokatow [op.i16, cnt.u16, x0.i16, y0.i16, ...] ... -1.i16
    (frame_len zawsze parzyste)
"""
import argparse, os, struct, subprocess, sys
import cv2
import numpy as np

AUDIO_HZ = 28150
W, H = 640, 480
MX, MY = 4, 4  # bezpieczny margines 4 px

def encode_polys(polys):
    """Koduje liste (op, pts) do bajtow Big-Endian zakonczonych -1.i16."""
    buf = bytearray()
    for op, pts in polys:
        buf += struct.pack(">hH", op, len(pts))
        for x, y in pts:
            buf += struct.pack(">hh", x, y)
    buf += struct.pack(">h", -1)
    return bytes(buf)

def vectorize_frame(gray, mode, threshold, eps_seq, vlim, k3):
    """Konwertuje klatke 640x480 gray na czysta liste wielokatow (op, pts)."""
    if mode == "badapple":
        # Twarde czarno-biale z lekkim wygładzeniem przeciwko szumowi AV1
        db = cv2.morphologyEx((cv2.medianBlur(gray, 3) < threshold).astype(np.uint8), cv2.MORPH_CLOSE, k3)
    elif mode == "median":
        # Ostry op-art: twarde progowanie + otwarcie morfologiczne (zero "wyplywania" XOR)
        raw = (gray < threshold).astype(np.uint8)
        db = cv2.morphologyEx(raw, cv2.MORPH_OPEN, np.ones((2, 2), dtype=np.uint8))
    else:
        # Intrinsic Gravity (ciemne demo 3D / glow / ksztalty) -> adaptacyjny kontrast + Otsu/prog
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        lo, hi = int(np.percentile(blur, 5)), int(np.percentile(blur, 95))
        if hi - lo < 18:
            # Prawie jednolita klatka (np. fade do czerni/bieli)
            return [(0, [(MX, MY), (W - 1 - MX, MY), (W - 1 - MX, H - 1 - MY), (MX, H - 1 - MY)])] if np.mean(blur) < 100 else []
        db = (blur > threshold).astype(np.uint8)
        db = cv2.morphologyEx(db, cv2.MORPH_OPEN, np.ones((2, 2), dtype=np.uint8))
        db = cv2.morphologyEx(db, cv2.MORPH_CLOSE, k3)

    if not np.any(db):
        return []

    cnts, hr = cv2.findContours(db, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hr is None:
        return []

    min_area = 10.0 if mode != "badapple" else 14.0
    items = []
    for i in range(len(cnts)):
        area = cv2.contourArea(cnts[i])
        if area < min_area:
            continue
        d, par = 0, int(hr[0, i, 3])
        while par != -1:
            d += 1
            par = int(hr[0, par, 3])
        items.append((d, area, i))
    items.sort(key=lambda t: (t[0], -t[1]))

    dp = []
    for eps in eps_seq:
        dp, vt = [], 0
        for d, area, i in items:
            if area < (18.0 if (d & 1) else min_area):
                continue
            pts = cv2.approxPolyDP(cnts[i], eps, True).reshape(-1, 2)
            m = []
            for x, y in pts:
                px = max(MX, min(W - 1 - MX, int(x)))
                py = max(MY, min(H - 1 - MY, int(y)))
                pt = (px, py)
                if not m or m[-1] != pt:
                    m.append(pt)
            while len(m) >= 3 and m[0] == m[-1]:
                m.pop()
            if len(m) >= 3:
                dp.append((d & 1, m))
                vt += len(m)
        if vt <= vlim:
            break
    return dp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--out-base", required=True, help="np. /path/badapple (utworzy .v64 i .pcm)")
    ap.add_argument("--mode", choices=("badapple", "median", "intrinsic"), required=True)
    ap.add_argument("--threshold", type=int, default=120)
    ap.add_argument("--vlim", type=int, default=2200, help="limit wierzcholkow na klatke")
    ap.add_argument("--fps", type=int, default=50)
    args = ap.parse_args()

    out_v64 = args.out_base + ".v64"
    out_pcm = args.out_base + ".pcm"
    os.makedirs(os.path.dirname(os.path.abspath(out_v64)), exist_ok=True)

    # 1. Audio: czysty signed 8-bit PCM 28150 Hz (zero dryfu, jak Astral Frontier!)
    print(f"[{args.mode}] Ekstrakcja audio {AUDIO_HZ} Hz s8 -> {out_pcm}", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", args.video, "-vn",
        "-af", f"highpass=f=35,lowpass=f=12500,alimiter=limit=0.88,aresample={AUDIO_HZ}:resampler=soxr,volume=0.85",
        "-f", "s8", "-ac", "1", "-ar", str(AUDIO_HZ), out_pcm
    ], check=True)
    aud_sz = os.path.getsize(out_pcm)
    print(f"    Audio OK: {aud_sz/1024/1024:.2f} MB ({aud_sz/AUDIO_HZ:.2f} s)", flush=True)

    # 2. Wektoryzacja strumienia wideo -> 640x480 @ 50 FPS
    w_s, h_s = map(int, subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0", args.video
    ], text=True).strip().split(","))

    # Zachowaj pelny kadr (fit + pad lub crop 4:3 dla badapple)
    if args.mode == "badapple":
        vf = f"scale={W}:{H}:flags=lanczos,fps={args.fps}"
        eps_seq = (1.0, 1.4, 2.0, 2.8, 3.8)
    elif args.mode == "median":
        vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:white,fps={args.fps}"
        eps_seq = (0.85, 1.25, 1.8, 2.5, 3.4)
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,fps={args.fps}"
        eps_seq = (1.2, 1.7, 2.4, 3.3, 4.5)

    k3 = np.ones((3, 3), dtype=np.uint8)
    proc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", args.video,
        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"
    ], stdout=subprocess.PIPE)

    fb = W * H
    frames_bytes = []
    prev_raw = None
    prev_enc = None
    uniq_cnt = 0
    total_polys = 0
    max_frame_sz = 0
    n_fr = 0

    while True:
        raw = proc.stdout.read(fb)
        if len(raw) < fb:
            break
        n_fr += 1
        if prev_raw is not None and raw == prev_raw:
            frames_bytes.append(b"")  # 0 = identyczna jak poprzednia!
            continue
        prev_raw = raw
        g = np.frombuffer(raw, dtype=np.uint8).reshape((H, W))
        polys = vectorize_frame(g, args.mode, args.threshold, eps_seq, args.vlim, k3)
        enc = encode_polys(polys)
        if prev_enc is not None and enc == prev_enc:
            frames_bytes.append(b"")
            continue
        prev_enc = enc
        uniq_cnt += 1
        total_polys += len(polys)
        if len(enc) > max_frame_sz:
            max_frame_sz = len(enc)
        # Bezpieczenstwo: limit 65534 B na pojedyncza klatke
        if len(enc) > 65530:
            enc = struct.pack(">h", -1)
        frames_bytes.append(enc)
        if n_fr % 1000 == 0:
            print(f"    [{args.mode}] {n_fr} klatek (uniq={uniq_cnt}, max_fr={max_frame_sz}B)...", flush=True)

    proc.wait()

    # Zapisz plik .v64
    with open(out_v64, "wb") as f:
        f.write(struct.pack(">4sIII", b"V64P", len(frames_bytes), AUDIO_HZ, 0))
        for enc in frames_bytes:
            f.write(struct.pack(">H", len(enc)))
            if enc:
                f.write(enc)

    sz = os.path.getsize(out_v64)
    print(f"    DONE [{args.mode}]: {len(frames_bytes)} klatek ({len(frames_bytes)/args.fps:.2f}s), uniq={uniq_cnt}, max_fr={max_frame_sz}B, plik={sz/1024/1024:.2f} MB", flush=True)

if __name__ == "__main__":
    main()
