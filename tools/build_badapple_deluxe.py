#!/usr/bin/env python3
import os, shutil, struct, subprocess, sys, tempfile, zipfile, cv2, numpy as np
sys.path.insert(0, "/home/malek69/amiga1200-vector-engine/tools")
from build_demo import mk_ico, mk_lha
from pack_640x480 import sync_xml

usb = "/run/media/malek69/EBF6-F1CB"
moje = os.path.join(usb, "moje dema")
os.makedirs(moje, exist_ok=True)
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")

with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(os.path.join(od, "BadappleA1200_AGA_THEA1200_FSUAE.zip")) as zf: zf.extractall(td)
    ep = next(os.path.join(r, "BADAPPLE_A1200") for r, _, fs in os.walk(td) if "BADAPPLE_A1200" in fs)
    raw = bytearray(open(ep, "rb").read())
    raw = bytearray(bytes(raw).replace(b"\x3b\x7c\x00\x40\x00\xa8", b"\x3b\x7c\x00\x16\x00\xa8").replace(b"\x3b\x7c\x00\x40\x00\xb8", b"\x3b\x7c\x00\x16\x00\xb8"))
    idx = raw.find(b"\x3b\x7c\x00\x36\x00\xa8")
    if idx != -1: raw[idx+2:idx+4] = b"\x00\x18"; raw[idx+8:idx+10] = b"\x00\x18"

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

    # Wykryj i usun jednoklatkowe blyski pelnoekranowe (odwrocenie calego ekranu > 65% na 1-2 klatki)
    h0 = hdata[0]
    all_o = sorted(o for th, offs in rels[0] if th == 0 for o in offs)
    ftbl, cur = [], []
    for o in all_o:
        cur = (cur + [o]) if (not cur or o == cur[-1] + 4) else [o]
        if len(cur) > len(ftbl): ftbl = cur
    n_fr, ts = len(ftbl), ftbl[0]
    ptrs = [struct.unpack(">I", h0[o:o+4])[0] for o in ftbl]
    cov = {}
    for p in set(ptrs):
        cp = p + 2; cv_img = np.zeros((120, 160), dtype=np.uint8)
        while cp + 4 <= len(h0):
            op, cnt = struct.unpack(">hH", h0[cp:cp+4])
            if op < 0: break
            if cnt >= 3 and op in (0, 1):
                pts = (np.frombuffer(h0[cp+4:cp+4+cnt*4], dtype=">i2").reshape((-1, 2)) // 4).astype(np.int32)
                cv2.fillPoly(cv_img, [pts], 1 if op == 0 else 0)
            cp += 4 + cnt * 4
        cov[p] = -1.0 if cp == p + 2 else float(np.mean(cv_img))
    for k in range(1, n_fr - 1):
        if cov[ptrs[k]] < 0.0 and cov[ptrs[k-1]] >= 0.0 and cov[ptrs[k+1]] >= 0.0:
            ptrs[k] = ptrs[k-1]
    for _ in range(2):
        for k in range(1, n_fr - 1):
            if abs(cov[ptrs[k]] - cov[ptrs[k-1]]) > 0.28 and abs(cov[ptrs[k+1]] - cov[ptrs[k-1]]) < 0.20:
                ptrs[k] = ptrs[k-1]
        for k in range(1, n_fr - 2):
            if abs(cov[ptrs[k]] - cov[ptrs[k-1]]) > 0.28 and abs(cov[ptrs[k+1]] - cov[ptrs[k-1]]) > 0.28 and abs(cov[ptrs[k+2]] - cov[ptrs[k-1]]) < 0.20:
                ptrs[k] = ptrs[k-1]; ptrs[k+1] = ptrs[k-1]
    h0[ts:ts+n_fr*4] = b"".join(struct.pack(">I", p) for p in ptrs)

    out = bytearray(struct.pack(">IIIII", 0x3f3, 0, n_h, 0, n_h - 1)) + b"".join(struct.pack(">I", s) for s in hdr_sizes)
    for i in range(n_h):
        out += (struct.pack(">II", htypes[i], len(hdata[i])//4) + hdata[i]) if htypes[i] in (0x3e9, 0x3ea) else struct.pack(">II", 0x3eb, hdata[i])
        if rels[i]: out += struct.pack(">I", 0x3ec) + b"".join(struct.pack(">II", len(offs), th) + struct.pack(f">{len(offs)}I", *offs) for th, offs in rels[i]) + struct.pack(">I", 0)
        out += struct.pack(">I", 0x3f2)
    out = bytearray(bytes(out).replace(b"\x48\xe8\x00\xf0\xff\xf0\x48\xe9\x00\xf0\xff\xf0", b"\x4e\x71" * 6))
    open(ep, "wb").write(out)

    slv = open(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")).read().format(DEMO_TITLE="Bad Apple!! AGA 640x480", DEMO_CREDITS="(ZUN / Anira | malek69)", EXE_NAME="BADAPPLE_A1200")
    slv = slv.replace("dc.l    $00680000", "dc.l    $00780000").replace("add.l   #$00010000,a1", "add.l   #$00340000,a1").replace("add.l   #$00010000,a0", "add.l   #$00340000,a0")
    open(f"{td}/slv.s", "w").write(slv)
    pr = f"{td}/pkg"; pd = f"{pr}/BadappleA1200_AGA"; os.makedirs(pd, exist_ok=True)
    shutil.copy2(ep, f"{pd}/BADAPPLE_A1200")
    subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{pd}/BadappleA1200_AGA.slave"), cwd=td, check=True)
    open(f"{pr}/BadappleA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=BadappleA1200_AGA.slave", "NoMMU")))
    open(f"{pd}/BadappleA1200_AGA.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=BadappleA1200_AGA.slave", "NoMMU")))
    for dst in [f"{usb}/BadappleA1200_AGA_THEA1200.lha", f"{moje}/BadappleA1200_AGA_THEA1200.lha"]: mk_lha(dst, pr)
    print("OK: Bad Apple!! 640x480 AGA (zero blyskow + krystaliczne audio)!")
sync_xml()
