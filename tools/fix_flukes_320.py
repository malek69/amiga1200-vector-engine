#!/usr/bin/env python3
import os, shutil, subprocess, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha
from pack_640x480 import sync_xml

usb = "/run/media/malek69/EBF6-F1CB"
v113 = os.path.expanduser("~/amiga1200-vector-engine/releases/v1.1.3")
slv_tpl = open(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")).read()

for zip_fn, sub, exe, out_lha, title in [
    ("FlukeA1200_AGA_020_FSUAE.zip", "FlukeA1200_AGA", "FLUKE_A1200", "FlukeA1200_AGA_THEA1200.lha", "Fluke AGA 320x256"),
    ("Fluke2_AGA_020_FSUAE.zip", "Fluke2_AGA", "FLUKE2_A1200", "Fluke2_AGA_THEA1200.lha", "Fluke 2 AGA 320x256"),
]:
    with tempfile.TemporaryDirectory() as td:
        with zipfile.ZipFile(os.path.join(v113, zip_fn)) as zf: zf.extractall(td)
        exe_src = next(os.path.join(r, exe) for r, _, fs in os.walk(td) if exe in fs)
        pr = f"{td}/pkg"; pd = f"{pr}/{sub}"; os.makedirs(pd, exist_ok=True)
        shutil.copy2(exe_src, f"{pd}/{exe}")
        open(f"{td}/slv.s", "w").write(slv_tpl.format(DEMO_TITLE=title, DEMO_CREDITS="(Fluke / AGA)", EXE_NAME=exe))
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{pd}/{sub}.slave"), cwd=td, check=True)
        open(f"{pr}/{sub}.info", "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={sub}.slave", "NoMMU")))
        open(f"{pd}/{sub}.info", "wb").write(mk_ico(4, "WHDLoad", (f"SLAVE={sub}.slave", "NoMMU")))
        mk_lha(os.path.join(usb, out_lha), pr)
        print("OK (czyste 320x256):", out_lha)

sync_xml()
