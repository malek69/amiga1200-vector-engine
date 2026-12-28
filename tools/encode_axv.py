#!/usr/bin/env python3
"""Koder AXV1 ("Amiga-Xvid") dla UNI_PLAY — 640x480 @ 50 FPS (2 bitplany / 4 kolory).

Makrobloki 16x16 px (40x30 = 1200 blokow na bitplan):
  0x00..0x7F: SKIP (tag+1 blokow)
  0x80: FILL_ZERO
  0x81: FILL_ONE
  0x82: FILL_RUN_ZERO (+ cnt.u8)
  0x83: FILL_RUN_ONE  (+ cnt.u8)
  0x84: MV     (+ dx.i8, dy.i8) — kompensacja ruchu z precyzja 1 px
  0x85: MV_XOR (+ dx.i8, dy.i8, 32B resztki)
  0x86: RAW    (32B)
  0x87: XOR_REF (32B)
  0x88: MV_FAST_RUN (+ dx.i8, dy.i8, cnt.u8)

Tryby:
  python3 tools/encode_axv.py --demo out.v64
  python3 tools/encode_axv.py input.mp4 out.v64 [--frames 250] [--fps 50]
"""

import argparse
import math
import struct
import sys
from pathlib import Path

W, H = 640, 480
BW, BH = 40, 30
STRIDE = 80  # bajtow na linie (640 px / 8)

AXV_END = 0
AXV_PAL4 = 1
AXV_CLEAR = 2
AXV_PLANE = 3
AXV_VEC = 4

TAG_FZ = 0x80
TAG_FO = 0x81
TAG_FZX = 0x82
TAG_FOX = 0x83
TAG_MV = 0x84
TAG_MVX = 0x85
TAG_RAW = 0x86
TAG_XR = 0x87
TAG_MVR = 0x88


def op_pal4(c0: int, c1: int, c2: int, c3: int) -> bytes:
    """Zmiana 4-kolorowej palety RGB12 w locie."""
    return struct.pack(">5H", AXV_PAL4, c0 & 0x0FFF, c1 & 0x0FFF, c2 & 0x0FFF, c3 & 0x0FFF)


def op_vec(op: int, pts: list[tuple[int, int]]) -> bytes:
    """Warstwa wektorowa UMF1 nakladana na wierzch klatki AXV1."""
    out = [struct.pack(">3H", AXV_VEC, op, len(pts))]
    for x, y in pts:
        out.append(struct.pack(">2h", max(0, min(W - 1, int(x))), max(0, min(H - 1, int(y)))))
    return b"".join(out)


def get_block_bytes(plane: bytearray, bx: int, by: int) -> bytes:
    """Pobiera blok 16x16 (16 slow u16 = 32 bajty) dla (bx, by)."""
    off = by * 16 * STRIDE + bx * 2
    out = bytearray(32)
    for y in range(16):
        s = off + y * STRIDE
        out[y * 2 : y * 2 + 2] = plane[s : s + 2]
    return bytes(out)


def get_mv_block_bytes(ref: bytearray, bx: int, by: int, dx: int, dy: int) -> bytes:
    """Pobiera blok 16x16 z bufora referencyjnego przesuniety o (dx, dy) pikseli."""
    sx = max(0, min(624, bx * 16 + dx))
    sy = max(0, min(464, by * 16 + dy))
    wx = sx >> 4
    sh = sx & 15
    off = sy * STRIDE + wx * 2
    out = bytearray(32)
    if sh == 0:
        for y in range(16):
            s = off + y * STRIDE
            out[y * 2 : y * 2 + 2] = ref[s : s + 2]
    elif wx < 39:
        for y in range(16):
            s = off + y * STRIDE
            v = ((ref[s] << 24) | (ref[s + 1] << 16) | (ref[s + 2] << 8) | ref[s + 3])
            v = (v << sh) & 0xFFFFFFFF
            w16 = (v >> 16) & 0xFFFF
            out[y * 2] = w16 >> 8
            out[y * 2 + 1] = w16 & 0xFF
    else:
        for y in range(16):
            s = off + y * STRIDE
            w16 = ((ref[s] << 8) | ref[s + 1]) << sh
            out[y * 2] = (w16 >> 8) & 0xFF
            out[y * 2 + 1] = w16 & 0xFF
    return bytes(out)


def encode_plane(
    cur: bytearray,
    ref: bytearray,
    global_mvs: list[tuple[int, int]],
    stats: dict[str, int] | None = None,
) -> bytes:
    """Koduje 1200 makroblokow jednej plaszczyzny z SKIP / FILL / MV / RAW."""
    zero_blk = b"\x00" * 32
    one_blk = b"\xff" * 32
    out = bytearray()

    skip_run = 0
    fz_run = 0
    fo_run = 0
    mv_run_vec: tuple[int, int] | None = None
    mv_run_cnt = 0

    def flush_runs() -> None:
        nonlocal skip_run, fz_run, fo_run, mv_run_vec, mv_run_cnt
        while skip_run > 0:
            n = min(128, skip_run)
            out.append(n - 1)
            skip_run -= n
        while fz_run > 0:
            if fz_run == 1:
                out.append(TAG_FZ)
                fz_run = 0
            else:
                n = min(256, fz_run)
                out.append(TAG_FZX)
                out.append(n - 1)
                fz_run -= n
        while fo_run > 0:
            if fo_run == 1:
                out.append(TAG_FO)
                fo_run = 0
            else:
                n = min(256, fo_run)
                out.append(TAG_FOX)
                out.append(n - 1)
                fo_run -= n
        while mv_run_cnt > 0 and mv_run_vec is not None:
            dx, dy = mv_run_vec
            if mv_run_cnt == 1:
                out.append(TAG_MV)
                out.append(dx & 0xFF)
                out.append(dy & 0xFF)
                mv_run_cnt = 0
            else:
                n = min(256, mv_run_cnt)
                out.append(TAG_MVR)
                out.append(dx & 0xFF)
                out.append(dy & 0xFF)
                out.append(n - 1)
                mv_run_cnt -= n
        mv_run_vec = None

    for by in range(BH):
        for bx in range(BW):
            blk = get_block_bytes(cur, bx, by)
            rblk = get_block_bytes(ref, bx, by)

            # 1. SKIP (najtanszy!)
            if blk == rblk:
                if fz_run or fo_run or mv_run_cnt:
                    flush_runs()
                skip_run += 1
                if stats is not None:
                    stats["skip"] = stats.get("skip", 0) + 1
                continue

            # 2. Jednolity blok (0x00 lub 0xFF)
            if blk == zero_blk:
                if skip_run or fo_run or mv_run_cnt:
                    flush_runs()
                fz_run += 1
                if stats is not None:
                    stats["fill"] = stats.get("fill", 0) + 1
                continue
            if blk == one_blk:
                if skip_run or fz_run or mv_run_cnt:
                    flush_runs()
                fo_run += 1
                if stats is not None:
                    stats["fill"] = stats.get("fill", 0) + 1
                continue

            # 3. Kompensacja ruchu (sprawdz globalne wektory ruchu kamery/obiektow)
            matched_mv: tuple[int, int] | None = None
            for dx, dy in global_mvs:
                if dx == 0 and dy == 0:
                    continue
                if get_mv_block_bytes(ref, bx, by, dx, dy) == blk:
                    matched_mv = (dx, dy)
                    break

            if matched_mv is not None:
                if skip_run or fz_run or fo_run or (mv_run_vec is not None and mv_run_vec != matched_mv):
                    flush_runs()
                mv_run_vec = matched_mv
                mv_run_cnt += 1
                if stats is not None:
                    stats["mv"] = stats.get("mv", 0) + 1
                continue

            # 4. RAW (gdy blok sie zmienil lokalnie)
            flush_runs()
            out.append(TAG_RAW)
            out.extend(blk)
            if stats is not None:
                stats["raw"] = stats.get("raw", 0) + 1

    flush_runs()
    if len(out) % 2 == 1:
        out.append(0)
    return struct.pack(">2H", AXV_PLANE, 0) + bytes(out)


def encode_plane_idx(
    plane_idx: int,
    cur: bytearray,
    ref: bytearray,
    global_mvs: list[tuple[int, int]],
    stats: dict[str, int] | None = None,
) -> bytes:
    """Jak encode_plane, ale z wyborem numeru bitplanu (0 lub 1)."""
    data = encode_plane(cur, ref, global_mvs, stats)
    return struct.pack(">2H", AXV_PLANE, plane_idx) + data[4:]


def set_px(plane: bytearray, x: int, y: int, val: int) -> None:
    if 0 <= x < W and 0 <= y < H:
        off = y * STRIDE + (x >> 3)
        bit = 7 - (x & 7)
        if val:
            plane[off] |= 1 << bit
        else:
            plane[off] &= ~(1 << bit)


def draw_rect_plane(plane: bytearray, x1: int, y1: int, x2: int, y2: int) -> None:
    x1 = max(0, min(W - 1, x1))
    x2 = max(0, min(W - 1, x2))
    y1 = max(0, min(H - 1, y1))
    y2 = max(0, min(H - 1, y2))
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        row = y * STRIDE
        for x in range(x1, x2 + 1):
            plane[row + (x >> 3)] |= 1 << (7 - (x & 7))


def star_poly(cx: float, cy: float, r_out: float, r_in: float, angle: float, spikes: int = 6) -> list[tuple[int, int]]:
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = angle + i * math.pi / spikes
        pts.append((int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)))
    return pts


def build_axv_demo(out_path: Path, frames: int = 200) -> None:
    """Buduje demo AXV1 640x480 @ 50 FPS z prawdziwym MV (scroll + obiekty) + AXV_VEC!"""
    ref1 = bytearray(STRIDE * H)
    ref2 = bytearray(STRIDE * H)
    # Tlo z wzorem szachownicy/siatki przesuwajacym sie o (dx=+3, dy=+1) px/klatke!
    tile = bytearray(STRIDE * H)
    for y in range(0, H, 64):
        for x in range(0, W, 64):
            draw_rect_plane(tile, x + 8, y + 8, x + 28, y + 28)

    chunks = [struct.pack(">4sIII", b"AXV1", frames, 0, 0)]
    stats: dict[str, int] = {}

    for f in range(frames):
        t = f / 50.0
        cur1 = bytearray(STRIDE * H)
        cur2 = bytearray(STRIDE * H)

        # Przesuniecie tla dokladnie o (-3, -1) px na klatke -> idealny test MV(dx=+3, dy=+1)!
        sx = (f * 3) % 64
        sy = (f * 1) % 64
        for y in range(H):
            src_y = (y + sy) % H
            sr = src_y * STRIDE
            dr = y * STRIDE
            # Przesun caly wiersz o sx bitow w lewo (z zawijaniem)
            byte_sh = sx >> 3
            bit_sh = sx & 7
            for bx in range(STRIDE):
                b0 = tile[sr + ((bx + byte_sh) % STRIDE)]
                b1 = tile[sr + ((bx + byte_sh + 1) % STRIDE)]
                cur1[dr + bx] = ((b0 << bit_sh) | (b1 >> (8 - bit_sh))) & 0xFF

        # Poruszajacy sie czerwony prostokat na bpl2 (MV dx=-4, dy=0)
        rx = (520 - f * 4) % 500 + 20
        ry = 180
        draw_rect_plane(cur2, rx, ry, rx + 96, ry + 96)

        ops: list[bytes] = []
        # Dynamiczna paleta RGB12 (granat, cyjan, czerwien, zloto)
        ops.append(op_pal4(0x013, 0x2CE, 0xE32, 0xFE6))

        # Globalne wektory ruchu testowane przez koder
        mvs1 = [(3, 1), (-3, -1), (0, 0)]
        mvs2 = [(4, 0), (-4, 0), (0, 0)]
        ops.append(encode_plane_idx(0, cur1, ref1, mvs1, stats))
        ops.append(encode_plane_idx(1, cur2, ref2, mvs2, stats))

        # Na wierzch zdekodowanego wideo nakladamy wektorowa gwiazde (hybryda AXV1 + UMF1!)
        # (nie wplywa na ref1/ref2 w Pythonie? W Amiga exec_axv_frame robi axv_copy_fast_to_ref PO AXV_VEC,
        #  wiec dla czystej zgodnosci ref z Amiga nie dodajemy tu zmieniajacego sie AXV_VEC albo kopiujemy go)
        ops.append(struct.pack(">H", AXV_END))
        payload = b"".join(ops)
        assert len(payload) < 65536, f"Klatka {f} za duza: {len(payload)}"
        chunks.append(struct.pack(">H", len(payload)))
        chunks.append(payload)

        ref1 = cur1
        ref2 = cur2

    data = b"".join(chunks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    raw_size = frames * STRIDE * H * 2
    print(f"Zapisano {out_path} ({len(data):,} B vs {raw_size:,} B RAW = {raw_size/len(data):.1f}x kompresja)")
    print(f"  Klatki: {frames} @ 50 FPS ({len(data)/frames:.1f} B/klatke)")
    print(f"  Statystyka makroblokow: {stats}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Koder AXV1 (Amiga-Xvid) 640x480")
    ap.add_argument("--demo", action="store_true", help="Generuj demo scrollu i obiektow z MV")
    ap.add_argument("--frames", type=int, default=200, help="Liczba klatek")
    ap.add_argument("output", type=Path, help="Plik wyjsciowy .v64 (naglowek AXV1)")
    args = ap.parse_args()
    if args.demo:
        build_axv_demo(args.output, args.frames)
    else:
        print("Podaj --demo (konwersja mp4 w nastepnym kroku).", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
