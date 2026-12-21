import os, re, shutil, struct, hashlib, zipfile, tempfile, subprocess
ROOT = os.path.expanduser("~/amiga1200-vector-engine")
SRC_ZIP = os.path.join(ROOT, "releases/THEA1200_Stock_v1.0.5_Demos_Pack.zip")
SLV_SRC = open(os.path.join(ROOT, "src/whdload_slave.s")).read()
DEMOS = [("BadappleA1200_AGA_THEA1200.lha","BadappleA1200_AGA","BadappleA1200_AGA.slave","BADAPPLE_A1200","Bad Apple!! AGA 640x480"),("MedianA1200_AGA_THEA1200.lha","MedianA1200_AGA","MedianA1200_AGA.slave","MEDIAN_A1200","Median AGA 640x480"),("Intrinsicgravity_THEA1200.lha","Intrinsicgravity","Intrinsicgravity.slave","IntrinsicGravity","Intrinsic Gravity AGA"),("FlukeA1200_AGA_THEA1200.lha","FlukeA1200_AGA","FlukeA1200_AGA.slave","FLUKE_A1200","Fluke AGA"),("Fluke2_AGA_THEA1200.lha","Fluke2_AGA","Fluke2_AGA.slave","FLUKE2_A1200","Fluke 2 AGA")]

def mk_ico(slave):
    tt = [b"SLAVE=" + slave.encode(), b"NoMMU"]
    body = bytearray(78 + 54 + 4 + sum(4 + len(t) + 1 for t in tt))
    body[0:4] = b"\xe3\x10\x00\x01"; body[48] = 4; body[54:58] = b"\x00\x00\x00\x01"
    p = 78 + 54
    struct.pack_into(">I", body, p, (len(tt) + 1) * 4); p += 4
    for t in tt:
        struct.pack_into(">I", body, p, len(t) + 1); p += 4; body[p:p+len(t)] = t; p += len(t) + 1
    return bytes(body)

def mk_lha(out_p, root_d):
    if os.path.exists(out_p): os.remove(out_p)
    subprocess.run(["lha", "aq", out_p] + sorted(os.listdir(root_d)), cwd=root_d, check=True)

def main():
    with tempfile.TemporaryDirectory() as td:
        zipfile.ZipFile(SRC_ZIP).extractall(td)
        out_stage = os.path.join(td, "stage")
        demos_out = os.path.join(out_stage, "demos")
        xml_dir = os.path.join(out_stage, "THEA1200/whdboot/game-data")
        os.makedirs(demos_out, exist_ok=True); os.makedirs(xml_dir, exist_ok=True)
        xml_lines = []
        for fn, sub, slv_name, exe_name, title in DEMOS:
            work = os.path.join(td, "w_" + sub)
            os.makedirs(work, exist_ok=True)
            subprocess.run(["lha", "xq", os.path.join(td, "demos", fn)], cwd=work, check=True)
            s_code = SLV_SRC.replace('"Vector Engine 3D AGA v2.0.3"', f'"{title}"').replace('"VECTOR_ENGINE"', f'"{exe_name}"')
            s_path = os.path.join(work, "slv.s")
            open(s_path, "w").write(s_code)
            slv_out = os.path.join(work, sub, slv_name)
            subprocess.run(["vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", "-I" + os.path.join(ROOT, "src"), s_path, "-o", slv_out], check=True)
            open(os.path.join(work, sub + ".info"), "wb").write(mk_ico(slv_name))
            open(os.path.join(work, sub, sub + ".info"), "wb").write(mk_ico(slv_name))
            mk_lha(os.path.join(demos_out, fn), work)
            sha = hashlib.sha1(open(slv_out, "rb").read()).hexdigest()
            hw = "CPU=68020\nJIT=FALSE" if "Fluke" in sub else "CPU=68040\nJIT=TRUE"
            base = fn[:-4]
            xml_lines.append(f'\t<game filename="{base}" sha1="{sha}"><name>{base}</name><subpath>{sub}</subpath><slave_count>1</slave_count><slave_default>{slv_name}</slave_default><slave_libraries>False</slave_libraries><slave number="1"><filename>{slv_name}</filename><datapath /><custom></custom></slave><hardware>CHIPSET=AGA\n{hw}\nFAST_RAM=8\nPRIMARY_CONTROL=JOYSTICK\nPORT0=MOUSE\nPORT1=JOY\nSCREEN_AUTOHEIGHT=TRUE\nSCREEN_CENTERH=SMART\nSCREEN_CENTERV=SMART</hardware></game>\n')
        open(os.path.join(xml_dir, "whdload_db_append.xml"), "w").write("".join(xml_lines))
        if os.path.exists(SRC_ZIP): os.remove(SRC_ZIP)
        with zipfile.ZipFile(SRC_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
            for r, ds, fs in os.walk(out_stage):
                ds.sort()
                for f in sorted(fs):
                    fp = os.path.join(r, f)
                    zf.write(fp, os.path.relpath(fp, out_stage))
        print("ZAKTUALIZOWANO:", SRC_ZIP)

if __name__ == "__main__":
    main()
