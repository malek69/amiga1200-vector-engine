#!/usr/bin/env python3
import glob, os, shutil, struct, subprocess, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha

root_d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_d = os.path.join(root_d, "src")
bld_d = os.path.join(root_d, "build_stage1")
rel_d = os.path.join(root_d, "releases")
os.makedirs(bld_d, exist_ok=True)
os.makedirs(rel_d, exist_ok=True)

exe_p = os.path.join(bld_d, "VECTOR_ENGINE")
subprocess.run(["vasmm68k_mot", "-m68040", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "main.s", "-o", exe_p], cwd=src_d, check=True)
os.chmod(exe_p, 0o755)
os.makedirs(os.path.join(bld_d, "S"), exist_ok=True)
open(os.path.join(bld_d, "S", "startup-sequence"), "w").write("VECTOR_ENGINE\n")

raw = open(exe_p, "rb").read()
n_h = struct.unpack(">I", raw[8:12])[0]
h_sizes = [struct.unpack(">I", raw[20 + i*4 : 24 + i*4])[0] for i in range(n_h)]
pos = 20 + n_h * 4
offsets, rels, cur_h = {}, {}, 0
while cur_h < n_h and pos < len(raw):
    ht = struct.unpack(">I", raw[pos:pos+4])[0] & 0x3fffffff; pos += 4
    if ht in (0x3e9, 0x3ea):
        sz = struct.unpack(">I", raw[pos:pos+4])[0] * 4; pos += 4
        offsets[cur_h] = (pos, sz); pos += sz
    elif ht == 0x3eb: pos += 4
    elif ht == 0x3ec:
        ro = pos
        while True:
            cnt = struct.unpack(">I", raw[pos:pos+4])[0]; pos += 4
            if cnt == 0: break
            pos += 4 + cnt * 4
        rels[cur_h] = (ro, pos - ro)
    elif ht == 0x3f2: cur_h += 1

alloc_asm, load_asm, reloc_asm = [], [], []
for i, raw_sz in enumerate(h_sizes):
    b_sz = ((raw_sz & 0x3fffffff) * 4 + 15) & ~15
    if raw_sz & 0x40000000:
        alloc_asm += ["\tmove.l\td3,(a3)+", f"\tadd.l\t#${b_sz:08x},d3"]
    else:
        alloc_asm += ["\tmove.l\td4,(a3)+", f"\tadd.l\t#${b_sz:08x},d4"]
    if i in offsets and offsets[i][1] > 0:
        off, sz = offsets[i]
        load_asm += [f"\tmove.l\t#${sz:08x},d0", f"\tmove.l\t#${off:08x},d1", "\tlea\t_e(pc),a0", f"\tmove.l\t{i*4}(a4),a1", "\tjsr\t76(a2)"]
    if i in rels:
        roff, rsz = rels[i]
        reloc_asm += [
            f"\tmove.l\t#${rsz:08x},d0", f"\tmove.l\t#${roff:08x},d1", "\tlea\t_e(pc),a0", "\tmove.l\td5,a1", "\tjsr\t76(a2)",
            "\tmove.l\td5,a0", f"\tmove.l\t{i*4}(a4),a1",
            f".rb{i}:\tmove.l\t(a0)+,d7", f"\tbeq.s\t.re{i}", "\tmove.l\t(a0)+,d0", "\tlsl.w\t#2,d0", "\tmove.l\t(a4,d0.w),d2",
            f".rl{i}:\tmove.l\t(a0)+,d1", "\tadd.l\td2,(a1,d1.l)", "\tsubq.l\t#1,d7", f"\tbne.s\t.rl{i}", f"\tbra.s\t.rb{i}", f".re{i}:"
        ]

slave_src = "\n".join([
    "\tsection code,code",
    "ws:\tmoveq\t#-1,d0", "\trts", '\tdc.b\t"WHDLOADS"', "\tdc.w\t17,$0036", "\tdc.l\t$00200000,0",
    "\tdc.w\t_start-ws,0,0", "\tdc.b\t0,$59", "\tdc.l\t$00680000", "\tdc.w\t_n-ws,_c-ws,_i-ws,0",
    "\tdc.l\t0", "\tdc.w\t0,0",
    '_n:\tdc.b\t"Vector Engine 3D AGA",0', '_c:\tdc.b\t"2026 Malek69",0',
    '_i:\tdc.b\t"AGA 640x480 3D Demo",0', '_e:\tdc.b\t"VECTOR_ENGINE",0', "\teven",
    "_start:\tlea\trl(pc),a1", "\tmove.l\ta0,(a1)", "\tmove.l\ta0,a2",
    "\tlea\t$00040000,a0", "\tmove.l\t#(1769472/4)-1,d0", ".clc:\tclr.l\t(a0)+", "\tsubq.l\t#1,d0", "\tbpl.s\t.clc",
    "\tmove.l\t#$00040000,d3", "\tlea\tws(pc),a1", "\tmove.l\t$20(a1),d4", "\tmove.l\td4,d5", "\tadd.l\t#$00580000,d5",
    "\tlea\thb(pc),a3", "\tmove.l\ta3,a4",
] + alloc_asm + load_asm + reloc_asm + [
    "\tmove.l\trl(pc),a2", "\tjsr\t84(a2)", "\tlea\thb(pc),a4", "\tmove.l\t(a4),a1",
    "\tsub.l\ta0,a0", "\tmoveq\t#1,d0", "\tjsr\t(a1)",
    "\tmove.l\trl(pc),a2", "\tpea\t0.w", "\tmove.l\t(sp)+,-(sp)", "\tpea\t0.w", "\tjmp\t4(a2)",
    "\teven", "rl:\tdc.l\t0", "hb:\tds.l\t32", "ws_end:", "\tend"
]) + "\n"
open(os.path.join(src_d, "whdload_slave.s"), "w").write(slave_src)

with tempfile.TemporaryDirectory() as td:
    pr = os.path.join(td, "pkg")
    pd = os.path.join(pr, "VectorEngine3D_AGA")
    os.makedirs(pd, exist_ok=True)
    shutil.copy2(exe_p, os.path.join(pd, "VECTOR_ENGINE"))
    subprocess.run(["vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "-I.", "whdload_slave.s", "-o", os.path.join(pd, "VectorEngine3D_AGA.slave")], cwd=src_d, check=True)
    open(os.path.join(pr, "VectorEngine3D_AGA.info"), "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=VectorEngine3D_AGA.slave", "NoMMU")))
    open(os.path.join(pd, "VectorEngine3D_AGA.info"), "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=VectorEngine3D_AGA.slave", "NoMMU")))
    mk_lha(os.path.join(rel_d, "VectorEngine3D_AGA_v2.0.3.lha"), pr)
    zip_out = os.path.join(rel_d, "VectorEngine3D_AGA_v2.0.3_FSUAE.zip")
    if os.path.exists(zip_out): os.remove(zip_out)
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe_p, "VECTOR_ENGINE")
        zf.write(os.path.join(bld_d, "S", "startup-sequence"), "S/startup-sequence")

for u in glob.glob(os.path.expanduser("~/.var/app/com.blitterstudio.amiberry/data/amiberry/*/save-data/Autoboot/*.uae")):
    os.remove(u)
print("OK! Relokacje:", list(rels.keys()))
