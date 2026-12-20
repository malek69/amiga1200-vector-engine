#!/usr/bin/env python3
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_demo import mk_ico, mk_lha
from pack_640x480 import sync_xml

usb = "/run/media/malek69/EBF6-F1CB"

# 1. Napraw Fluke i Fluke 2 (usun S/, skompiluj .slave z -no-opt z demo_2d_src/whdload_slave.s)
fluke_slv = open(os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")).read()
for fn, sub, exe, title in [
    ("FlukeA1200_AGA_THEA1200.lha", "FlukeA1200_AGA_THEA1200", "FLUKE_A1200", "Fluke AGA 640x480"),
    ("Fluke2_AGA_THEA1200.lha", "Fluke2_AGA_THEA1200", "FLUKE2_A1200", "Fluke 2 AGA 640x480"),
]:
    arc = os.path.join(usb, fn)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["lha", "x", "-q", arc], cwd=td, check=True)
        shutil.rmtree(os.path.join(td, "S"), ignore_errors=True)
        open(f"{td}/slv.s", "w").write(fluke_slv.format(DEMO_TITLE=title, DEMO_CREDITS="(Fluke / AGA)", EXE_NAME=exe))
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", f"{td}/{sub}/{sub}.slave"), cwd=td, check=True)
        mk_lha(arc, td)
        print("OK:", fn)

# 2. Napraw Astral Frontier PL i EN (skompiluj poprawny AstralFrontier_OpenSpace_AGA.slave z src/whdload_slave.s z -no-opt!)
af_slv = open(os.path.expanduser("~/amiga1200-vector-engine/src/whdload_slave.s")).read()
af_slv = af_slv.replace("VECTOR_ENGINE", "AstralFrontier").replace("VectorEngine3D AGA", "Astral Frontier: Solaris AGA").replace("dc.l    $00700000", "dc.l    $00680000")
for fn in ["AstralFrontier_Solaris_AGA_PL.lha", "AstralFrontier_Solaris_AGA_EN.lha"]:
    arc = os.path.join(usb, fn)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["lha", "x", "-q", arc], cwd=td, check=True)
        open(f"{td}/slv.s", "w").write(af_slv)
        slv_out = f"{td}/AstralFrontier_OpenSpace_AGA/AstralFrontier_OpenSpace_AGA.slave"
        subprocess.run(("vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "slv.s", "-o", slv_out), cwd=td, check=True)
        assert os.path.getsize(slv_out) > 500
        mk_lha(arc, td)
        print("OK:", fn)

sync_xml()
