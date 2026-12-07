#!/usr/bin/env python3
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
BUILD = os.path.join(ROOT, "build")

def main():
    os.makedirs(BUILD, exist_ok=True)
    subprocess.run(["python3", os.path.join(ROOT, "tools", "build_highpoly_scenes.py")], check=True)
    import shutil; shutil.copyfile(os.path.join(ROOT, "data", "hp_meshes.i"), os.path.join(SRC, "hp_meshes.i"))
    out_exe = os.path.join(BUILD, "VectorEngine3D")
    subprocess.run([
        "vasmm68k_mot", "-m68040", "-DFULL_RES", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym",
        f"-I{SRC}", os.path.join(SRC, "main.s"), "-o", out_exe
    ], check=True)
    print(f"[BUILD OK] {out_exe} ({os.path.getsize(out_exe)} B)")

if __name__ == "__main__":
    main()
