import os, shutil, subprocess, sys, tempfile
DEMOS = [
    "releases/v1.1.0/BadappleA1200_AGA_THEA1200.lha",
    "releases/v1.1.0/Intrinsicgravity_THEA1200.lha",
    "releases/v1.1.0/MedianA1200_AGA_THEA1200.lha",
    "releases/v1.1.3/FlukeA1200_AGA_THEA1200.lha",
    "releases/v1.1.3/Fluke2_AGA_THEA1200.lha",
    "releases/VectorEngine3D_AGA_v2.0.3.lha",
]
arc = DEMOS[(int(sys.argv[1]) - 1) if len(sys.argv) > 1 else 0]
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["lha", "x", "-q", os.path.abspath(arc)], cwd=td, check=True)
    sub = next(d for d in os.listdir(td) if os.path.isdir(os.path.join(td, d)))
    slv = next(f for f in os.listdir(os.path.join(td, sub)) if f.endswith(".slave"))
    os.makedirs(os.path.join(td, "C"), exist_ok=True)
    os.makedirs(os.path.join(td, "S"), exist_ok=True)
    shutil.copy2("/home/malek69/AuraStudio-IDE/thea1200_usb_base/THEA1200/whdboot/WHDLoad", os.path.join(td, "C", "WHDLoad"))
    open(os.path.join(td, "S", "startup-sequence"), "w").write(f"cd {sub}\nC:WHDLoad {slv} PRELOAD\n")
    subprocess.run(["fs-uae", "--amiga_model=A1200", "--chip_memory=2048", "--fast_memory=8192", "--kickstart_file=/home/malek69/Dokumenty/FS-UAE/Kickstarts/AmigaVision.rom", f"--hard_drive_0={td}"])
