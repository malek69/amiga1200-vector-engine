#!/usr/bin/env python3
import os, shutil, subprocess, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
BUILD = os.path.join(ROOT, "build")

def main():
    os.makedirs(BUILD, exist_ok=True)
    subprocess.run(["python3", os.path.join(ROOT, "tools", "build_highpoly_scenes.py")], check=True)
    shutil.copyfile(os.path.join(ROOT, "data", "hp_meshes.i"), os.path.join(SRC, "hp_meshes.i"))

    out_exe = os.path.join(BUILD, "VectorEngine3D")
    subprocess.run([
        "vasmm68k_mot", "-m68040", "-DFULL_RES", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym",
        f"-I{SRC}", os.path.join(SRC, "main.s"), "-o", out_exe
    ], check=True)

    # Spakuj auto-bootowalna paczke FS-UAE / THEA1200 (.zip)
    pkg_dir = os.path.join(BUILD, "pkg_tmp", "VectorEngine3D")
    os.makedirs(os.path.join(pkg_dir, "S"), exist_ok=True)
    shutil.copyfile(out_exe, os.path.join(pkg_dir, "VectorEngine3D"))
    with open(os.path.join(pkg_dir, "S", "startup-sequence"), "w", encoding="ascii") as f:
        f.write("VectorEngine3D\n")

    zip_path = os.path.join(BUILD, "VectorEngine3D_AGA_v2.0.0_FSUAE.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for base, _, files in os.walk(os.path.join(BUILD, "pkg_tmp")):
            for fn in files:
                fp = os.path.join(base, fn)
                zf.write(fp, os.path.relpath(fp, os.path.join(BUILD, "pkg_tmp")))
    shutil.rmtree(os.path.join(BUILD, "pkg_tmp"), ignore_errors=True)
    print(f"[BUILD OK] {out_exe} ({os.path.getsize(out_exe)} B) + {zip_path}")

if __name__ == "__main__":
    main()
