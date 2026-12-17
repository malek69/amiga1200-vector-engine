#!/usr/bin/env python3
import hashlib, os, shutil, subprocess, tempfile, zipfile

usb = "/run/media/malek69/EBF6-F1CB"
moje = os.path.join(usb, "moje dema")
repo = os.path.expanduser("~/amiga1200-vector-engine")
out_dir = os.path.join(repo, "releases", "thea1200-stock-v1.0.0-pack")
os.makedirs(out_dir, exist_ok=True)

demos = [
    ("BadappleA1200_AGA_THEA1200.lha", "BadappleA1200_AGA", "BadappleA1200_AGA.slave", "Bad Apple!! AGA (640x480 Non-Interlaced)"),
    ("MedianA1200_AGA_THEA1200.lha", "MedianA1200_AGA", "MedianA1200_AGA.slave", "Median AGA (640x480 Non-Interlaced)"),
    ("Intrinsicgravity_THEA1200.lha", "Intrinsicgravity", "Intrinsicgravity.slave", "Intrinsic Gravity AGA (640x480 Non-Interlaced)"),
    ("FlukeA1200_AGA_THEA1200.lha", "FlukeA1200_AGA", "FlukeA1200_AGA.slave", "Fluke AGA (320x256)"),
    ("Fluke2_AGA_THEA1200.lha", "Fluke2_AGA", "Fluke2_AGA.slave", "Fluke 2 AGA (320x256)"),
]

with tempfile.TemporaryDirectory() as td:
    demos_dir = os.path.join(td, "demos")
    cfg_dir = os.path.join(td, "THEA1200", "whdboot", "game-data")
    os.makedirs(demos_dir, exist_ok=True)
    os.makedirs(cfg_dir, exist_ok=True)

    xml_entries = ['<!-- THEA1200 DEMOS PACK v1.0.0 (malek69) -->\n']
    readme_lines = [
        "# THEA1200 Demos Pack (for Stock Factory Firmware v1.0.0)",
        "",
        "Zestaw 5 dem scenowych AGA przygotowanych i przetestowanych specjalnie dla **fabrycznego THEA1200 prosto z pudełka (firmware v1.0.0, bez aktualizacji systemu)** oraz **Amiberry** (`CPU=68040`, `JIT=TRUE`, `FAST_RAM=8`, `CHIPSET=AGA`).",
        "",
        "## Zawartość paczki",
        "",
        "| Plik `.lha` | Produkcja | Rozdzielczość | SHA-1 |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for fn, sub, slv, desc in demos:
        src = os.path.join(moje, fn)
        dst = os.path.join(demos_dir, fn)
        shutil.copy2(src, dst)
        sha1 = hashlib.sha1(open(dst, "rb").read()).hexdigest()
        base = fn[:-4]
        readme_lines.append(f"| `{fn}` | {desc} | AGA | `{sha1}` |")
        xml_entries.append(
            f'        <game filename="{base}" sha1="{sha1}"><name>{base}</name>'
            f'<subpath>{sub}</subpath><slave_count>1</slave_count>'
            f'<slave_default>{slv}</slave_default><slave_libraries>False</slave_libraries>'
            f'<slave number="1"><filename>{slv}</filename><datapath /><custom></custom></slave>'
            f'<hardware>CHIPSET=AGA\nCPU=68040\nJIT=TRUE\nFAST_RAM=8\nPRIMARY_CONTROL=JOYSTICK\n'
            f'PORT0=MOUSE\nPORT1=JOY\nSCREEN_AUTOHEIGHT=TRUE\nSCREEN_CENTERH=SMART\nSCREEN_CENTERV=SMART</hardware></game>\n'
        )

    readme_lines += [
        "",
        "## Instalacja na pendrivie USB dla THEA1200",
        "",
        "1. Skopiuj wszystkie pliki `.lha` z folderu `demos/` do katalogu głównego pendrive'a USB (FAT32).",
        "2. Otwórz na pendrivie plik `THEA1200/whdboot/game-data/whdload_db.xml` i wklej zawartość pliku `THEA1200/whdboot/game-data/whdload_db_append.xml` tuż przed znacznikiem `</whdbooter>`.",
        "3. Podłącz pendrive do **THEA1200** i uruchom wybrane demo z menu USB.",
    ]

    open(os.path.join(cfg_dir, "whdload_db_append.xml"), "w", encoding="utf-8").write("".join(xml_entries))
    open(os.path.join(td, "README_THEA1200.md"), "w", encoding="utf-8").write("\n".join(readme_lines) + "\n")

    zip_path = os.path.join(out_dir, "THEA1200_Stock_v1.0.0_Demos_Pack.zip")
    if os.path.exists(zip_path): os.remove(zip_path)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for r, dirs, files in os.walk(td):
            dirs.sort()
            for f in sorted(files):
                fp = os.path.join(r, f)
                zf.write(fp, os.path.relpath(fp, td))
    print("Zbudowano paczke:", zip_path, f"({os.path.getsize(zip_path)} B)")

# Publikacja na GitHubie
subprocess.run(["git", "add", "tools/publish_thea1200_pack.py", "tools/run_orig_median_640x480.py", "tools/build_badapple_deluxe.py", "tools/fix_gravity_short.py", "tools/fix_flukes_320.py"], cwd=repo, check=False)
subprocess.run(["git", "commit", "-m", "Add THEA1200 Demos Pack v1.0.0 builder and release scripts"], cwd=repo, check=False)
subprocess.run(["git", "push"], cwd=repo, check=False)

tag = "thea1200-stock-v1.0.0-pack"
subprocess.run(["gh", "release", "delete", tag, "--yes"], cwd=repo, check=False)
subprocess.run([
    "gh", "release", "create", tag,
    os.path.join(out_dir, "THEA1200_Stock_v1.0.0_Demos_Pack.zip"),
    "--title", "THEA1200 Demos Pack (for Stock Factory Firmware v1.0.0)",
    "--notes", "Kompletna paczka 5 dem AGA dla fabrycznego THEA1200 prosto z pudełka (firmware v1.0.0 bez upgrade'u) oraz Amiberry (Bad Apple!!, Median, Intrinsic Gravity, Fluke, Fluke 2) wraz z gotową konfiguracją whdload_db.xml i instrukcją instalacji."
], cwd=repo, check=True)
