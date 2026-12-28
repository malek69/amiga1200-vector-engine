#!/usr/bin/env python3
"""
auto_pack_yt.py - Automatyczny konwerter YouTube / MP4 -> Amiga 1200 / THEA1200 (UNI_PLAY)

Uzycie:
  python3 tools/auto_pack_yt.py <url_yt_lub_plik.mp4> <nazwa_bazowa> [--out-dir DIR] [--mode auto|v64|r32] [--max-sec S]

Co robi na automacie:
  1. Jesli podano URL YouTube -> pobiera najlepsza wersje <=1080p przez yt-dlp.
  2. Analizuje probki z calego filmu (nasycenie, kontrast, liczba kolorow, krawedzie).
  3. Automatycznie wybiera najlepszy silnik w UNI_PLAY:
       - czarno-bialy / geometryczny -> V64Q (640x480 @ 50 FPS, dynamiczna paleta op=-2, VFR, LZ4 -9)
       - pelnokolorowy / animacja 2D -> R32L (320x200 @ 25 FPS, 32 kol. PLANAR, paleta per scena, XOR delta, LZ4 -9)
  4. Wykrywa ciecia scen i liczy statystyki kompresji.
  5. Tworzy <out-dir>/<nazwa>.pcm (14075 Hz s8) oraz <nazwa>.v64 lub <nazwa>.r32.
"""
import argparse, os, struct, subprocess, sys, tempfile
import cv2
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def download_yt(url, dst_mp4):
    print(f"[1/4] Pobieranie z YouTube: {url}", flush=True)
    subprocess.run([
        "yt-dlp", "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
        "--merge-output-format", "mp4", "-o", dst_mp4, url
    ], check=True)
    return dst_mp4

def analyze_video(video_path, samples=24):
    """Analizuje film: wykrywa czy lepiej pasuje do V64Q (wektory) czy R32L (32-kol. raster)."""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    nfr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = nfr / max(fps, 1.0)
    sat_vals, edge_vals, uniq_col_vals, bimodal_vals = [], [], [], []
    prev_hist = None
    scene_cuts = 0

    for k in range(samples):
        t = (dur * (k + 0.5)) / float(samples)
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
        ok, fr = cap.read()
        if not ok:
            continue
        sm = cv2.resize(fr, (160, 90), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
        sat_vals.append(float(np.mean(hsv[:, :, 1])))
        # Ile pikseli jest blisko czerni lub bieli (ostry kontrast jak Bad Apple / Median / Gravity)
        bw = float(np.mean((gray < 40) | (gray > 215)))
        bimodal_vals.append(bw)
        # Gestosc krawedzi Canny
        ed = cv2.Canny(gray, 80, 180)
        edge_vals.append(float(np.mean(ed > 0)))
        # Przyblizona liczba unikalnych kolorow (po kwantyzacji 4-bitowej jak na AGA!)
        aga = (sm >> 4).astype(np.uint8)
        codes = (aga[:,:,0].astype(np.uint32) << 8) | (aga[:,:,1].astype(np.uint32) << 4) | aga[:,:,2].astype(np.uint32)
        uniq_col_vals.append(len(np.unique(codes)))
        # Prosta detekcja ciec scen (korelacja histogramu)
        hist = cv2.calcHist([gray], [0], None, [32], [0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None:
            corr = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
            if corr < 0.72:
                scene_cuts += 1
        prev_hist = hist

    cap.release()
    info = {
        "dur": dur,
        "fps": fps,
        "mean_sat": float(np.mean(sat_vals)) if sat_vals else 0.0,
        "bimodal_bw": float(np.mean(bimodal_vals)) if bimodal_vals else 0.0,
        "mean_edge": float(np.mean(edge_vals)) if edge_vals else 0.0,
        "mean_aga_colors": float(np.mean(uniq_col_vals)) if uniq_col_vals else 0.0,
        "est_scene_cuts": scene_cuts,
    }
    # Decyzja matematyczna: jesli duzo czystej czerni/bieli i malo kolorow -> V64Q wektory!
    if info["bimodal_bw"] >= 0.62 and info["mean_aga_colors"] <= 260:
        info["rec_mode"] = "v64"
    elif info["mean_sat"] < 28.0 and info["bimodal_bw"] >= 0.45:
        info["rec_mode"] = "v64"
    else:
        info["rec_mode"] = "r32"
    return info

def extract_pcm(video_path, out_pcm, max_sec=None):
    print(f"[3/4] Ekstrakcja audio 14075 Hz s8 -> {out_pcm}", flush=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", video_path]
    if max_sec:
        cmd += ["-t", str(max_sec)]
    cmd += [
        "-vn",
        "-af", "highpass=f=35,lowpass=f=6500,alimiter=limit=0.88,aresample=14075:resampler=soxr,volume=0.85",
        "-f", "s8", "-ac", "1", "-ar", "14075", out_pcm
    ]
    subprocess.run(cmd, check=True)
    return os.path.getsize(out_pcm)

def main():
    ap = argparse.ArgumentParser(description="Automatyczny konwerter YT/MP4 -> Amiga UNI_PLAY (V64Q / R32L)")
    ap.add_argument("source", help="URL YouTube lub sciezka do pliku .mp4")
    ap.add_argument("name", help="Nazwa bazowa pliku wyjsciowego (bez rozszerzenia)")
    ap.add_argument("--out-dir", default=os.path.join(REPO, "releases", "auto_pack"))
    ap.add_argument("--mode", choices=("auto", "v64", "r32"), default="auto")
    ap.add_argument("--max-sec", type=float, default=None)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    out_base = os.path.join(args.out_dir, args.name)

    with tempfile.TemporaryDirectory() as td:
        if args.source.startswith("http://") or args.source.startswith("https://"):
            video_path = download_yt(args.source, os.path.join(td, "src.mp4"))
        else:
            video_path = args.source
            if not os.path.exists(video_path):
                print(f"BLAD: nie znaleziono pliku {video_path}", file=sys.stderr)
                sys.exit(1)

        print("[2/4] Analiza matematyczna scen i dobor silnika...", flush=True)
        info = analyze_video(video_path)
        mode = info["rec_mode"] if args.mode == "auto" else args.mode
        print(
            f"      dlugosc={info['dur']:.1f}s | fps={info['fps']:.1f} | "
            f"sat={info['mean_sat']:.1f} | bw={info['bimodal_bw']:.2f} | "
            f"kolory_AGA={info['mean_aga_colors']:.0f} | ciecia={info['est_scene_cuts']}"
        )
        print(f"      -> Wybrany silnik: {mode.upper()} (UNI_PLAY DH0:{args.name})", flush=True)

        aud_sz = extract_pcm(video_path, out_base + ".pcm", args.max_sec)
        print(f"      Audio OK: {aud_sz/1024/1024:.2f} MB", flush=True)

        print(f"[4/4] Kodowanie {mode.upper()}...", flush=True)
        if mode == "r32":
            import build_r32_movie as br32
            br32.convert(video_path, out_base, fps=25, max_sec=args.max_sec)
            out_file = out_base + ".r32"
        else:
            import vectorize_dynpal_640p as vd
            # Zarejestruj tymczasowy wpis i uzyj pelnego V64Q (dynamiczna paleta op=-2 + VFR)
            tmp_key = "_auto_job"
            vd.CONFIGS[tmp_key] = {
                "video": video_path,
                "pad": "black",
                "eps": 0.9,
                "vlim": 1800,
                "min_a": 8.0,
            }
            old_stage = vd.STAGE
            vd.STAGE = args.out_dir
            try:
                vd.encode_demo(tmp_key)
                src_v64 = os.path.join(args.out_dir, f"{tmp_key}.v64")
                out_file = out_base + ".v64"
                if os.path.exists(src_v64):
                    os.replace(src_v64, out_file)
            finally:
                vd.STAGE = old_stage

        print("\n=== GOTOWE ===")
        print(f"Plik wideo : {out_file} ({os.path.getsize(out_file)/1024/1024:.2f} MB)")
        print(f"Plik audio : {out_base}.pcm ({aud_sz/1024/1024:.2f} MB)")
        print(f"Odpalenie  : UNI_PLAY DH0:{args.name}")

if __name__ == "__main__":
    main()
