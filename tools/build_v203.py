#!/usr/bin/env python3
import os, shutil, subprocess, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha

repo = os.path.expanduser("~/amiga1200-vector-engine")
src_d = os.path.join(repo, "src")
bld_d = os.path.join(repo, "build_stage1")
rel_d = os.path.join(repo, "releases")
os.makedirs(bld_d, exist_ok=True)
os.makedirs(rel_d, exist_ok=True)

# 1. Aktualizacja wersji v2.0.0 -> v2.0.3 w src/main.s
ms_p = os.path.join(src_d, "main.s")
ms = open(ms_p).read().replace("v2.0.0", "v2.0.3")
open(ms_p, "w").write(ms)

# 2. Kompilacja silnika 3D v2.0.3 (68040 + AGA 256 kolorow)
exe_p = os.path.join(bld_d, "VECTOR_ENGINE")
subprocess.run(["vasmm68k_mot", "-m68040", "-Fhunkexe", "-kick1hunks", "-nosym", "-I.", "main.s", "-o", exe_p], cwd=src_d, check=True)
os.chmod(exe_p, 0o755)
os.makedirs(os.path.join(bld_d, "S"), exist_ok=True)
open(os.path.join(bld_d, "S", "startup-sequence"), "w").write("VECTOR_ENGINE\n")

# 3. Czysty WHDLoad .slave v2.0.3 (z resload_FlushCache zamiast movec, -no-opt)
slv_p = os.path.join(src_d, "whdload_slave.s")
slv_txt = open(slv_p).read().replace("v2.0.0", "v2.0.3")
slv_txt = slv_txt.replace("movec   cacr,d0\n        or.w    #$0808,d0\n        movec   d0,cacr", "move.l  rl(pc),a2\n        jsr     56(a2)")
open(slv_p, "w").write(slv_txt)

with tempfile.TemporaryDirectory() as td:
    pr = os.path.join(td, "pkg")
    pd = os.path.join(pr, "VectorEngine3D_AGA")
    os.makedirs(pd, exist_ok=True)
    shutil.copy2(exe_p, os.path.join(pd, "VECTOR_ENGINE"))
    subprocess.run(["vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "-I.", "whdload_slave.s", "-o", os.path.join(pd, "VectorEngine3D_AGA.slave")], cwd=src_d, check=True)
    open(os.path.join(pr, "VectorEngine3D_AGA.info"), "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=VectorEngine3D_AGA.slave", "Data=VectorEngine3D_AGA", "NoMMU")))
    open(os.path.join(pd, "VectorEngine3D_AGA.info"), "wb").write(mk_ico(4, "WHDLoad", ("SLAVE=VectorEngine3D_AGA.slave", "NoMMU")))

    lha_out = os.path.join(rel_d, "VectorEngine3D_AGA_v2.0.3.lha")
    mk_lha(lha_out, pr)

    zip_out = os.path.join(rel_d, "VectorEngine3D_AGA_v2.0.3_FSUAE.zip")
    if os.path.exists(zip_out): os.remove(zip_out)
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe_p, "VECTOR_ENGINE")
        zf.write(os.path.join(bld_d, "S", "startup-sequence"), "S/startup-sequence")

print("GOTOWE: VectorEngine3D_AGA_v2.0.3 zbudowane!")
