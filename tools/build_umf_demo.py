#!/usr/bin/env python3
"""Generator testowego dema UMF1 (Universal Modular Frame) dla UNI_PLAY.

Tworzy plik .v64 z naglowkiem 'UMF1', w ktorym kazda klatka jest budowana
przez modularne opcode'y ("robaczki"):
  0 = UMF_END          ()
  1 = UMF_PAL4         (c0, c1, c2, c3 — RGB12)
  2 = UMF_CLEAR        ()
  3 = UMF_RECT         (op, x1, y1, x2, y2)
  4 = UMF_VEC          (op, cnt, x0, y0, ...)
  5 = UMF_WORM         (op, x, y, dx, dy, steps, size)

Uzycie:
  python3 tools/build_umf_demo.py [sciezka_wyjsciowa.v64]
"""

import math
import struct
import sys
from pathlib import Path

UMF_END = 0
UMF_PAL4 = 1
UMF_CLEAR = 2
UMF_RECT = 3
UMF_VEC = 4
UMF_WORM = 5

W, H = 640, 480


def op_pal4(c0: int, c1: int, c2: int, c3: int) -> bytes:
    """Zmiana 4-kolorowej palety RGB12 w locie."""
    return struct.pack(">5H", UMF_PAL4, c0 & 0x0FFF, c1 & 0x0FFF, c2 & 0x0FFF, c3 & 0x0FFF)


def op_clear() -> bytes:
    """Wyczyszczenie obu bitplanow."""
    return struct.pack(">H", UMF_CLEAR)


def op_rect(op: int, x1: int, y1: int, x2: int, y2: int) -> bytes:
    """Prostokat XOR fill na bitplanie 1 (op=0/1) lub 2 (op=2/3)."""
    x1 = max(0, min(W - 1, int(x1)))
    y1 = max(0, min(H - 1, int(y1)))
    x2 = max(0, min(W - 1, int(x2)))
    y2 = max(0, min(H - 1, int(y2)))
    return struct.pack(">6H", UMF_RECT, op, x1, y1, x2, y2)


def op_vec(op: int, pts: list[tuple[int, int]]) -> bytes:
    """Dowolny wielokat XOR fill (op=0/1 bpl1, op=2/3 bpl2)."""
    out = [struct.pack(">3H", UMF_VEC, op, len(pts))]
    for x, y in pts:
        cx = max(0, min(W - 1, int(x)))
        cy = max(0, min(H - 1, int(y)))
        out.append(struct.pack(">2h", cx, cy))
    return b"".join(out)


def op_worm(op: int, x: int, y: int, dx: int, dy: int, steps: int, size: int) -> bytes:
    """Proceduralny 'robaczek' rysujacy serie kwadratow XOR size x size."""
    return struct.pack(">8h", UMF_WORM, int(op), int(x), int(y), int(dx), int(dy), int(steps), int(size))


def op_end() -> bytes:
    """Koniec strumienia klatki."""
    return struct.pack(">H", UMF_END)


def rgb12(r: float, g: float, b: float) -> int:
    """Konwersja RGB [0..1] do Amiga RGB12 ($0RGB)."""
    ri = max(0, min(15, int(round(r * 15))))
    gi = max(0, min(15, int(round(g * 15))))
    bi = max(0, min(15, int(round(b * 15))))
    return (ri << 8) | (gi << 4) | bi


def star_poly(cx: float, cy: float, r_out: float, r_in: float, angle: float, spikes: int = 5) -> list[tuple[int, int]]:
    """Gwiazda wielokatna obracana wokol (cx, cy)."""
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = angle + i * math.pi / spikes
        pts.append((int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)))
    return pts


def build_umf_demo(out_path: Path, frames: int = 250) -> None:
    """Buduje demko UMF1 (5 sekund @ 50 FPS) demonstrujace wszystkie moduly."""
    chunks = [struct.pack(">4sIII", b"UMF1", frames, 0, 0)]

    for f in range(frames):
        t = f / 50.0
        ops: list[bytes] = []

        # 1. Dynamiczna paleta 4-kolorowa zmieniajaca sie plynnie co klatke
        c0 = rgb12(0.03 + 0.04 * math.sin(t * 1.1), 0.02, 0.08 + 0.06 * math.cos(t * 0.7))
        c1 = rgb12(0.2 + 0.2 * math.sin(t * 2.0), 0.85, 1.0)
        c2 = rgb12(1.0, 0.25 + 0.2 * math.sin(t * 1.7), 0.15)
        c3 = rgb12(1.0, 0.95, 0.55)
        ops.append(op_pal4(c0, c1, c2, c3))

        # 2. Czysty start klatki (mozna tez pomijac dla efektow kumulacyjnych!)
        ops.append(op_clear())

        # 3. Tlo: ramka i pasy (UMF_RECT na obu bitplanach -> 4 kolory przez XOR)
        ops.append(op_rect(0, 20, 20, 620, 460))
        ops.append(op_rect(0, 32, 32, 608, 448))
        bar_y = int(80 + 280 * (0.5 + 0.5 * math.sin(t * 1.8)))
        ops.append(op_rect(2, 40, bar_y, 600, bar_y + 28))

        # 4. Glowny obiekt wektorowy: dwie obracajace sie gwiazdy (UMF_VEC)
        cx1 = 320 + 120 * math.cos(t * 1.3)
        cy1 = 240 + 70 * math.sin(t * 2.1)
        ops.append(op_vec(0, star_poly(cx1, cy1, 95, 38, t * 2.4, spikes=6)))

        cx2 = 320 - 120 * math.cos(t * 1.3)
        cy2 = 240 - 70 * math.sin(t * 2.1)
        ops.append(op_vec(2, star_poly(cx2, cy2, 78, 32, -t * 3.0, spikes=5)))

        # 5. Proceduralne "robaczki" (UMF_WORM): 14 bajtow na cala serie kwadratow!
        wx = 60 + int(40 * math.sin(t * 2.2))
        wy = 55
        ops.append(op_worm(0, wx, wy, 36, 0, 14, 18))

        wx2 = 60 + int(40 * math.cos(t * 2.2))
        wy2 = 408
        ops.append(op_worm(2, wx2, wy2, 36, 0, 14, 18))

        # Ukosny robaczek przelatujacy przez ekran
        diag_y = 70 + (f * 3) % 200
        ops.append(op_worm(2, 80, diag_y, 44, 16, 10, 22))

        ops.append(op_end())
        payload = b"".join(ops)
        assert len(payload) % 2 == 0, "Strumien UMF1 musi miec parzysta dlugosc"
        chunks.append(struct.pack(">H", len(payload)))
        chunks.append(payload)

    data = b"".join(chunks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(f"Zapisano {out_path} ({len(data):,} B, {frames} klatek, {len(data)/frames:.1f} B/klatke)")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/umf_test.v64")
    build_umf_demo(target)
