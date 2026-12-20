#!/usr/bin/env python3
import os, shutil, struct, subprocess, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha
from pack_640x480 import sync_xml

usb = "/run/media/malek69/EBF6-F1CB"
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")
with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(os.path.join(od, "MedianA1200_AGA_HiRes640_FSUAE.zip")) as zf: zf.extractall(td)
    ep = next(os.path.join(r, "MEDIAN_A1200") for r, _, fs in os.walk(td) if "MEDIAN_A1200" in fs)
    raw = bytearray(open(ep, "rb").read())
    idx = raw.find(b"\x3b\x7c\x00\x36\x00\xa8")
    if idx != -1: raw[idx+2:idx+4] = b"\x00\x02"; raw[idx+8:idx+10] = b"\x00\x02"
    for off in range(0, 8192, 2):
        if raw[off:off+2] == b"\x3b\x7c" and raw[off+4:off+6] in (b"\x00\xa6", b"\x00\xb6"):
            struct.pack_into(">H", raw, off+2, min(65535, struct.unpack(">H", raw[off+2:off+4])[0] * 2))
    raw = raw.replace(b"\x00\x8e\x2c\x81", b"\x00\x8e\x1a\x81").replace(b"\x00\x90\x2c\xc1", b"\x00\x90\xfa\xc1").replace(b"\x01\x08\x00\x00\x01\x0a\x00\x00", b"\x01\x08\xff\xb0\x01\x0a\xff\xb0")
    n_h = struct.unpack(">I", raw[8:12])[0]
    hdr_sizes = [struct.unpack(">I", raw[20+i*4:24+i*4])[0] for i in range(n_h)]
    pos = 20 + n_h * 4; hdata, htypes, rels, ch = [None]*n_h, [0]*n_h, [[] for _ in range(n_h)], 0
    while ch < n_h and pos < len(raw):
        ht = struct.unpack(">I", raw[pos:pos+4])[0] & 0xffff; pos += 4
        if ht in (0x3e9, 0x3ea): nl = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4; htypes[ch] = ht; hdata[ch] = bytearray(raw[pos:pos+nl*4]); pos += nl*4
        elif ht == 0x3eb: nl = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4; htypes[ch] = ht; hdata[ch] = nl
        elif ht == 0x3ec:
            while True:
                c = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4
                if c == 0: break
                th = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4; rels[ch].append((th, list(struct.unpack(f">{c}I", raw[pos:pos+c*4])))); pos += c*4
        elif ht == 0x3f2: ch += 1
    oa = len(hdata[3]); ha = bytearray(hdata[3][0::2])
    while len(ha) % 4: ha += b"\x00"
    hdata[3] = ha; hdr_sizes[3] = (hdr_sizes[3] & 0xc0000000) | (len(ha)//4)
    hdata[0] = bytearray(bytes(hdata[0]).replace(struct.pack(">I", oa), struct.pack(">I", len(ha))))
    out = bytearray(struct.pack(">IIIII", 0x3f3, 0, n_h, 0, n_h - 1))
    for s in hdr_sizes: out += struct.pack(">I", s)
    for i in range(n_h):
        out += (struct.pack(">II", htypes[i], len(hdata[i])//4) + hdata[i]) if htypes[i] in (0x3e9, 0x3ea) else struct.pack(">II", 0x3eb, hdata[i])
        if rels[i]:
            out += struct.pack(">I", 0x3ec)
            for th, offs in rels[i]: out += struct.pack(">II", len(offs), th) + struct.pack(f">{len(offs)}I", *offs)
            out += struct.pack(">I", 0)
        out += struct.pack(">I", 0x3f2)
    open(ep, "wb").write(out)
    slv_s = open(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")).read().format(DEMO_TITLE="Median AGA 640x480", DEMO_CREDITS="(Haujobb / 1998)", EXE_NAME="MEDIAN_A1200")
    open(f"{td}/slv.s", "w").write(slv_s)
    subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{td}/MedianA1200_AGA.slave"), cwd=td, check=True)
    pr = f"{td}/pkg"; pd = f"{pr}/MedianA1200_AGA"; os.makedirs(pd, exist_ok=True)
    shutil.copy2(ep, f"{pd}/MEDIAN_A1200"); shutil.copy2(f"{td}/MedianA1200_AGA.slave", f"{pd}/MedianA1200_AGA.slave")
    open(f"{pr}/MedianA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
    open(f"{pd}/MedianA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=MedianA1200_AGA.slave", "NoMMU")))
    for dst in [os.path.join(od, "MedianA1200_AGA_THEA1200.lha"), os.path.join(usb, "MedianA1200_AGA_THEA1200.lha")]: mk_lha(dst, pr)
    print(f"OK: {len(out)} B")
sync_xml()
