#!/usr/bin/env python3
"""
Amiga 1200 / THEA1200 Unified Vector Engine v2.0.0 — Zintegrowane Narzedzia CLI
Uzycie:
  python3 tools/vec_cli.py build                          # Kompiluje VectorEngine3D + paczke .zip/.lha
  python3 tools/vec_cli.py obj model.obj out.i [nazwa]    # Konwertuje .OBJ (Blender) -> siatka Gouraud .i + .hp3d
  python3 tools/vec_cli.py gen-meshes                     # Regeneruje wbudowane wysokopoligonowe siatki 3D
  python3 tools/vec_cli.py sync                           # Synchronizuje rdzen silnika z aether-falcon-vanguard
"""
import os, shutil, struct, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DATA = os.path.join(ROOT, "data")
BUILD = os.path.join(ROOT, "build")

def cmd_gen_meshes():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_highpoly_scenes.py")], check=True)
    shutil.copyfile(os.path.join(DATA, "hp_meshes.i"), os.path.join(SRC, "hp_meshes.i"))
    print("[OK] Siatki wysokopoligonowe zaktualizowane w data/hp_meshes.i oraz src/hp_meshes.i")

def cmd_obj(obj_path, out_i, mesh_name="custom_mesh"):
    from obj_to_hp_mesh import convert_obj
    convert_obj(obj_path, out_i, mesh_name)
    # Zapisz rowniez binarny plik .hp3d gotowy do wczytania z dysku przez disk_loader.i
    bin_path = os.path.splitext(out_i)[0] + ".hp3d"
    verts, tris = [], []
    with open(out_i, "r", encoding="utf-8") as f:
        sec = None
        for line in f:
            s = line.strip()
            if s.endswith("_verts:"): sec = "v"
            elif s.endswith("_tris:"): sec = "t"
            elif s.startswith("dc.w"):
                nums = [int(x.strip()) for x in s[4:].split(",")]
                if sec == "v" and len(nums) == 6: verts.append(nums)
                elif sec == "t" and len(nums) == 3: tris.append(nums)
    with open(bin_path, "wb") as bf:
        bf.write(b"HP3D" + struct.pack(">HH", len(verts), len(tris)))
        for v in verts: bf.write(struct.pack(">6h", *v))
        for t in tris: bf.write(struct.pack(">3H", *t))
    print(f"[HP3D BIN OK] {bin_path} ({os.path.getsize(bin_path)} B)")

def cmd_build():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_engine.py")], check=True)
    # Jesli dostepne lha -> utworz rowniez archiwum .lha dla RetroArch PUAE / Real A1200
    if shutil.which("lha"):
        lha_path = os.path.join(BUILD, "VectorEngine3D_AGA_v2.0.0.lha")
        if os.path.exists(lha_path): os.remove(lha_path)
        pkg_tmp = os.path.join(BUILD, "_lha_tmp", "VectorEngine3D")
        os.makedirs(os.path.join(pkg_tmp, "S"), exist_ok=True)
        shutil.copyfile(os.path.join(BUILD, "VectorEngine3D"), os.path.join(pkg_tmp, "VectorEngine3D"))
        with open(os.path.join(pkg_tmp, "S", "startup-sequence"), "w", encoding="ascii") as f:
            f.write("VectorEngine3D\n")
        subprocess.run(["lha", "-ao5", lha_path, "VectorEngine3D"], cwd=os.path.join(BUILD, "_lha_tmp"), check=True)
        shutil.rmtree(os.path.join(BUILD, "_lha_tmp"), ignore_errors=True)
        print(f"[LHA OK] {lha_path} ({os.path.getsize(lha_path)} B)")

def cmd_sync():
    game_dir = "/home/malek69/aether-falcon-vanguard"
    if os.path.isdir(game_dir):
        shutil.copyfile(os.path.join(SRC, "vector_engine_unified.i"), os.path.join(game_dir, "engine", "vector_engine_unified.i"))
        shutil.copyfile(os.path.join(SRC, "hp_meshes.i"), os.path.join(game_dir, "engine", "hp_meshes.i"))
        print("[SYNC OK] Zsynchronizowano vector_engine_unified.i oraz hp_meshes.i z aether-falcon-vanguard")
    else:
        print("[WARN] Nie znaleziono katalogu aether-falcon-vanguard")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(0)
    cmd = sys.argv[1].lower()
    if cmd == "build": cmd_build()
    elif cmd == "gen-meshes": cmd_gen_meshes()
    elif cmd == "sync": cmd_sync()
    elif cmd == "obj" and len(sys.argv) >= 4:
        cmd_obj(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "custom_mesh")
    else:
        print(__doc__.strip())
        sys.exit(1)
