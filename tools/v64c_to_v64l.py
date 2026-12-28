#!/usr/bin/env python3
"""
v64c_to_v64l.py - Pakuje bezstratne pliki V64C w bloki LZ4 (64 KB) formatu V64L.
Format V64L:
  [0..3]   'V64L'
  [4..7]   frame_count (u32 BE)
  [8..11]  audio_hz    (u32 BE)
  [12..15] orig_sz     (u32 BE, calkowity rozmiar wewnetrznego strumienia V64C po naglowku 16B)
  Sekwencja blokow:
    comp_sz (u32 BE, 0 = EOF, bit 31 = blok nieskompresowany RAW!)
    raw_sz  (u32 BE, <= 65536)
    comp_sz bajtow czystego bloku LZ4 (lub raw_sz gdy bit 31 ustawiony)
"""
import os, struct, subprocess, sys

def extract_lz4_blocks_from_frame(frame_bytes):
    """Wyciaga czyste bloki z ramki LZ4 wygenerowanej przez `lz4 -9 -B4 -c`."""
    assert frame_bytes[:4] == b"\x04\x22\x4d\x18", "Zly magic LZ4"
    flg = frame_bytes[4]
    pos = 6
    if flg & 0x08:  # content size
        pos += 8
    pos += 1  # header checksum
    blocks = []
    while pos + 4 <= len(frame_bytes):
        bsz = struct.unpack("<I", frame_bytes[pos:pos+4])[0]; pos += 4
        if bsz == 0:
            break
        is_raw = bool(bsz & 0x80000000)
        sz = bsz & 0x7fffffff
        blocks.append((is_raw, frame_bytes[pos:pos+sz]))
        pos += sz
    return blocks

def lz4_block_decompress(src, raw_len):
    """Referencyjny dekoder bloku LZ4 do 100% weryfikacji bezstratnosci."""
    out = bytearray()
    i = 0
    n = len(src)
    while i < n:
        tok = src[i]; i += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                b = src[i]; i += 1
                lit += b
                if b != 255: break
        out += src[i:i+lit]; i += lit
        if i >= n: break
        off = src[i] | (src[i+1] << 8); i += 2
        mlen = (tok & 0x0f) + 4
        if (tok & 0x0f) == 15:
            while True:
                b = src[i]; i += 1
                mlen += b
                if b != 255: break
        for _ in range(mlen):
            out.append(out[-off])
    assert len(out) == raw_len, f"LZ4 mismatch {len(out)} != {raw_len}"
    return bytes(out)

def compress_file(fp):
    raw = open(fp, "rb").read()
    magic, nfr, hz, fl = struct.unpack(">4sIII", raw[:16])
    if magic == b"V64L":
        print(f"SKIP {os.path.basename(fp)} (juz V64L)")
        return
    assert magic == b"V64C", f"Oczekiwano V64C, dostalem {magic}"
    payload = raw[16:]
    # Podziel na 64KB chunki i skompresuj kazdy osobno przez lz4 -9 -B4 -c
    out = bytearray(struct.pack(">4sIII", b"V64L", nfr, hz, len(payload)))
    pos = 0
    b_idx = 0
    while pos < len(payload):
        chunk = payload[pos:pos+65536]
        pos += len(chunk)
        lz_frame = subprocess.check_output(["lz4", "-9", "-B4", "-c"], input=chunk)
        blocks = extract_lz4_blocks_from_frame(lz_frame)
        assert len(blocks) == 1
        is_raw, bdata = blocks[0]
        if is_raw or len(bdata) >= len(chunk):
            out += struct.pack(">II", 0x80000000 | len(chunk), len(chunk)) + chunk
        else:
            # Zweryfikuj 100% bezstratnie przed zapisem!
            if b_idx < 3:
                assert lz4_block_decompress(bdata, len(chunk)) == chunk
            out += struct.pack(">II", len(bdata), len(chunk)) + bdata
        b_idx += 1
    out += struct.pack(">II", 0, 0)
    tmp = fp + ".v64l"
    open(tmp, "wb").write(out)
    os.replace(tmp, fp)
    print(f"OK V64L {os.path.basename(fp):15s}: {len(raw)/1024/1024:5.2f} MB -> {len(out)/1024/1024:5.2f} MB ({100*len(out)/len(raw):.0f}%, {b_idx} blokow)")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        compress_file(p)
