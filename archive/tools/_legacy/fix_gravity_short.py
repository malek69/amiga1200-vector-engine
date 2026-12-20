#!/usr/bin/env python3
import os, shutil, struct, subprocess, sys, tempfile, zipfile
sys.path.insert(0, "/home/malek69/amiga1200-vector-engine/tools")
from build_demo import mk_ico, mk_lha
from pack_640x480 import sync_xml

usb = "/run/media/malek69/EBF6-F1CB"
moje = os.path.join(usb, "moje dema")
os.makedirs(moje, exist_ok=True) if os.path.exists(usb) else None
od = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.0")

with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(os.path.join(od, "Intrinsicgravity_THEA1200_FSUAE.zip")) as zf: zf.extractall(td)
    ep = next(os.path.join(r, "IntrinsicGravity") for r, _, fs in os.walk(td) if "IntrinsicGravity" in fs)
    raw = bytearray(open(ep, "rb").read())
    idx = raw.find(b"\x3b\x7c\x00\x36\x00\xa8")
    if idx != -1: raw[idx+2:idx+4] = b"\x00\x1c"; raw[idx+8:idx+10] = b"\x00\x1c"
    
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
    h0 = hdata[0]; all_o = sorted(o for th, offs in rels[0] if th == 0 for o in offs); ftbl, cur = [], []
    for o in all_o:
        cur = (cur + [o]) if (not cur or o == cur[-1] + 4) else [o]
        if len(cur) > len(ftbl): ftbl = cur
    n_fr, ts = len(ftbl), ftbl[0]; ptrs = [struct.unpack(">I", h0[o:o+4])[0] for o in ftbl]
    keep = next((k for k in range(10, n_fr) if ptrs[k] > 3800000), n_fr); shift = (n_fr - keep) * 4
    nh0 = bytearray(h0[:ts-2]) + struct.pack(">H", keep) + b"".join(struct.pack(">I", ptrs[i]-shift) for i in range(keep)) + h0[ts+n_fr*4:ptrs[keep]]
    while len(nh0) % 4: nh0 += b"\x00"
    hdata[0] = nh0; hdr_sizes[0] = (hdr_sizes[0] & 0xc0000000) | (len(nh0)//4)
    rels[0] = [(th, [o for o in offs if o < (ts+keep*4 if th==0 else ts)]) for th, offs in rels[0]]
    out = bytearray(struct.pack(">IIIII", 0x3f3, 0, n_h, 0, n_h - 1)) + b"".join(struct.pack(">I", s) for s in hdr_sizes)
    for i in range(n_h):
        out += (struct.pack(">II", htypes[i], len(hdata[i])//4) + hdata[i]) if htypes[i] in (0x3e9, 0x3ea) else struct.pack(">II", 0x3eb, hdata[i])
        if rels[i]: out += struct.pack(">I", 0x3ec) + b"".join(struct.pack(">II", len(offs), th) + struct.pack(f">{len(offs)}I", *offs) for th, offs in rels[i]) + struct.pack(">I", 0)
        out += struct.pack(">I", 0x3f2)
    open(ep, "wb").write(out)
    slv = open(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")).read().format(DEMO_TITLE="Intrinsic Gravity 640x480", DEMO_CREDITS="(Still / 2011)", EXE_NAME="IntrinsicGravity")
    slv = slv.replace("dc.l    $00680000", "dc.l    $00780000").replace("add.l   #$00010000,a1", "add.l   #$00020000,a1").replace("add.l   #$00010000,a0", "add.l   #$00020000,a0")
    open(f"{td}/slv.s", "w").write(slv)
    pr = f"{td}/pkg"; pd = f"{pr}/Intrinsicgravity"; os.makedirs(pd, exist_ok=True)
    shutil.copy2(ep, f"{pd}/IntrinsicGravity")
    subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{pd}/Intrinsicgravity.slave"), cwd=td, check=True)
    open(f"{pr}/Intrinsicgravity.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=Intrinsicgravity.slave", "NoMMU")))
    open(f"{pd}/Intrinsicgravity.info", "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=Intrinsicgravity.slave", "NoMMU")))
    for dst in ([f"{od}/Intrinsicgravity_THEA1200.lha"] + ([f"{usb}/Intrinsicgravity_THEA1200.lha", f"{moje}/Intrinsicgravity_THEA1200.lha"] if os.path.exists(usb) else [])): mk_lha(dst, pr)
    print(f"OK: {len(out)} B")
sync_xml() if os.path.exists(usb) else None
