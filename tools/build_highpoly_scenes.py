#!/usr/bin/env python3
import math, os

def normalize(v):
    l = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]) or 1.0
    return (v[0]/l, v[1]/l, v[2]/l)

def fix_outward_winding(verts, tris):
    fixed = []
    for tri in tris:
        i0, i1, i2 = tri[0], tri[1], tri[2]
        mat = tri[3] if len(tri) > 3 else 32
        v0, v1, v2 = verts[i0], verts[i1], verts[i2]
        ux, uy, uz = v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2]
        vx, vy, vz = v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2]
        nx, ny, nz = uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx
        cx, cy, cz = (v0[0]+v1[0]+v2[0])/3.0, (v0[1]+v1[1]+v2[1])/3.0, (v0[2]+v1[2]+v2[2])/3.0
        if nx*cx + ny*cy + nz*cz < 0:
            fixed.append((i0, i2, i1, mat))
        else:
            fixed.append((i0, i1, i2, mat))
    return fixed

def compute_vertex_normals(verts, tris):
    vn = [[0.0, 0.0, 0.0] for _ in verts]
    for tri in tris:
        i0, i1, i2 = tri[0], tri[1], tri[2]
        v0, v1, v2 = verts[i0], verts[i1], verts[i2]
        ux, uy, uz = v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2]
        vx, vy, vz = v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2]
        nx, ny, nz = uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx
        for idx in (i0, i1, i2):
            vn[idx][0] += nx; vn[idx][1] += ny; vn[idx][2] += nz
    return [normalize(n) for n in vn]

# Rampy 256-kolorowej palety AGA (assets/pal256.bin):
# 32 = kobaltowy blekit, 64 = zloto/bursztyn, 96 = karmazyn/rubin, 128 = szmaragdowy turkus, 224 = srebrny chrom
def build_coriolis_hp():
    verts, tris = [], []
    segs = 20
    for i in range(segs):
        a = (2 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        verts.append((int(175*ca), int(175*sa), -28))
        verts.append((int(175*ca), int(175*sa),  28))
        verts.append((int(120*ca), int(120*sa), -40))
        verts.append((int(120*ca), int(120*sa),  40))
    c_base = len(verts)
    for i in range(segs):
        a = (2 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        verts.append((int(54*ca), int(54*sa), -58))
        verts.append((int(54*ca), int(54*sa),  58))
    verts += [(0, 0, -118), (0, 0, 118)]
    z_neg, z_pos = len(verts) - 2, len(verts) - 1

    for i in range(segs):
        j = (i + 1) % segs
        a0, a1, a2, a3 = i*4, i*4+1, i*4+2, i*4+3
        b0, b1, b2, b3 = j*4, j*4+1, j*4+2, j*4+3
        ring_mat = 64 if (i % 2 == 0) else 224
        tris += [
            (a0, b0, b1, ring_mat), (a0, b1, a1, ring_mat),
            (a2, a0, b0, 32),       (a2, b0, b2, 32),
            (a1, a3, b3, 64),       (a1, b3, b1, 64),
            (a3, b2, a2, 128),      (a3, b3, b2, 128),
        ]
        ca0, ca1 = c_base + i*2, c_base + i*2 + 1
        cb0, cb1 = c_base + j*2, c_base + j*2 + 1
        tris += [
            (ca0, cb0, cb1, 128), (ca0, cb1, ca1, 128),
            (z_neg, cb0, ca0, 96), (z_pos, ca1, cb1, 96)
        ]

    fixed_tris = []
    for i0, i1, i2, mat in tris:
        v0, v1, v2 = verts[i0], verts[i1], verts[i2]
        ux, uy, uz = v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2]
        vx, vy, vz = v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2]
        nx, ny, nz = uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx
        cx, cy, cz = (v0[0]+v1[0]+v2[0])/3.0, (v0[1]+v1[1]+v2[1])/3.0, (v0[2]+v1[2]+v2[2])/3.0
        if i0 < c_base:
            r_xy = math.sqrt(cx*cx + cy*cy) or 1.0
            ref_x, ref_y, ref_z = 147.0 * cx / r_xy, 147.0 * cy / r_xy, 0.0
        else:
            ref_x, ref_y, ref_z = 0.0, 0.0, 0.0
        if nx*(cx-ref_x) + ny*(cy-ref_y) + nz*(cz-ref_z) < 0:
            fixed_tris.append((i0, i2, i1, mat))
        else:
            fixed_tris.append((i0, i1, i2, mat))
    return verts, fixed_tris

def build_falcon_hp():
    rings = [
        ( 195,   0,   0,  4,  3),
        ( 130,  20,  10, 15,  9),
        (  55,  36,  18, 28, 16),
        ( -15,  42,  22, 34, 20),
        ( -90,  30,  20, 38, 20),
        (-145,  18,  15, 30, 15),
    ]
    verts, tris = [], []
    for z, y_top, y_bot, rx, ry in rings:
        for k in range(10):
            a = (2 * math.pi * k) / 10.0
            vx = int(rx * math.cos(a))
            vy = int((y_top if math.sin(a) >= 0 else y_bot) * math.sin(a))
            verts.append((vx, vy, z))
    for r in range(len(rings) - 1):
        for k in range(10):
            nk = (k + 1) % 10
            a0, a1 = r*10 + k, r*10 + nk
            b0, b1 = (r+1)*10 + k, (r+1)*10 + nk
            # Zlota owiewka kabiny (r=1,2), kobaltowy kadlub (32), karmazynowy tyl (96)
            if r in (1, 2) and k in (1, 2, 3):
                mat = 64
            elif r == 4:
                mat = 96
            elif k in (0, 5):
                mat = 224
            else:
                mat = 32
            tris += [(a0, b0, b1, mat), (a0, b1, a1, mat)]
    verts += [(0, 0, 212), (0, 2, -155)]
    nose, tail = len(verts) - 2, len(verts) - 1
    for k in range(10):
        nk = (k + 1) % 10
        tris += [(nose, nk, k, 64), (tail, 5*10 + k, 5*10 + nk, 96)]
    w_base = len(verts)
    verts += [
        ( 12,  4,  45), ( 125, -4, -75), ( 114, -8, -122), ( 12,  6, -115),
        ( 12, -4,  45), ( 125, -9, -75), ( 114,-13, -122), ( 12, -4, -115),
        (-12,  4,  45), (-125, -4, -75), (-114, -8, -122), (-12,  6, -115),
        (-12, -4,  45), (-125, -9, -75), (-114,-13, -122), (-12, -4, -115),
        ( 22, 18, -40), (  44, 68,-118), (  44, 68, -138), ( 22, 16, -130),
        (-22, 18, -40), ( -44, 68,-118), ( -44, 68, -138), (-22, 16, -130),
    ]
    for blk in range(6):
        b = w_base + blk * 4
        wmat = 128 if blk >= 4 else (224 if blk % 2 == 0 else 32)
        tris += [(b, b+1, b+2, wmat), (b, b+2, b+3, wmat)]
    return verts, fix_outward_winding(verts, tris)

def build_lucifer_hp():
    rings = [
        ( 240,  12,  12, 14, 12),
        ( 125,  38,  30, 46, 28),
        (  55,  56,  44, 72, 38),
        ( -65,  62,  48, 80, 42),
        (-170,  46,  38, 65, 34),
        (-235,  28,  24, 46, 24),
    ]
    verts, tris = [], []
    for z, yt, yb, rx, ry in rings:
        for k in range(10):
            a = (2 * math.pi * k) / 10.0
            vx = int(rx * math.cos(a))
            vy = int((yt if math.sin(a) >= 0 else yb) * math.sin(a))
            verts.append((vx, vy, z))
    for r in range(len(rings) - 1):
        for k in range(10):
            nk = (k + 1) % 10
            a0, a1 = r*10 + k, r*10 + nk
            b0, b1 = (r+1)*10 + k, (r+1)*10 + nk
            # Karmazynowy pancerz (96) + zlote pasy (64) + turkusowe reaktory boczne (128)
            if k in (2, 7) and r in (1, 2, 3):
                mat = 64
            elif k in (0, 5) and r in (2, 3):
                mat = 128
            else:
                mat = 96
            tris += [(a0, b0, b1, mat), (a0, b1, a1, mat)]
    verts += [(0, 0, 265), (0, 0, -248)]
    nose, tail = len(verts) - 2, len(verts) - 1
    for k in range(10):
        nk = (k + 1) % 10
        tris += [(nose, nk, k, 64), (tail, 5*10 + k, 5*10 + nk, 128)]
    b = len(verts)
    verts += [
        (-26, 50, -30), (26, 50, -30), (30, 92, -95), (-30, 92, -95),
        (-26, 50,-160), (26, 50,-160), (28, 88,-150), (-28, 88,-150),
        ( 68,  8,  75), (175,-14, -90), (158,-18,-200), ( 62,  6,-185),
        (-68,  8,  75), (-175,-14,-90), (-158,-18,-200), (-62,  6,-185),
    ]
    tris += [
        (b,b+1,b+2,64),(b,b+2,b+3,64),(b+3,b+2,b+6,64),(b+3,b+6,b+7,64),(b+4,b+7,b+6,64),(b+4,b+6,b+5,64),
        (b+8,b+9,b+10,224),(b+8,b+10,b+11,224),
        (b+12,b+13,b+14,224),(b+12,b+14,b+15,224),
    ]
    return verts, fix_outward_winding(verts, tris)

def export_hp_mesh(name, verts, tris):
    vnorms = compute_vertex_normals(verts, tris)
    out = [f"{name}_vcount equ {len(verts)}", f"{name}_verts:"]
    for (vx, vy, vz), (nx, ny, nz) in zip(verts, vnorms):
        out.append(f"        dc.w    {vx},{vy},{vz},{int(nx*255)},{int(ny*255)},{int(nz*255)}")
    out.append(f"{name}_tris:")
    out.append(f"        dc.w    {len(tris)}")
    for tri in tris:
        i0, i1, i2 = tri[0], tri[1], tri[2]
        mat = tri[3] if len(tri) > 3 else 32
        out.append(f"        dc.w    {i0},{i1},{i2},{mat}")
    return "\n".join(out)


def build_tunnel_hp():
    verts, tris = [], []
    rings = 10
    sides = 10
    for r in range(rings):
        z = 260 + r * 200
        rad = 320
        for s in range(sides):
            a = (2 * math.pi * s) / sides
            verts.append((int(rad * math.cos(a)), int(rad * math.sin(a)), z))
    for r in range(rings - 1):
        for s in range(sides):
            ns = (s + 1) % sides
            a0, a1 = r * sides + s, r * sides + ns
            b0, b1 = (r + 1) * sides + s, (r + 1) * sides + ns
            mat = 32 if ((r + s) % 2 == 0) else (128 if r % 2 == 0 else 64)
            # Scianki skierowane do srodka tunelu!
            tris += [(a0, b0, b1, mat), (a0, b1, a1, mat)]
    vnorms = [normalize((-x, -y, 0)) for (x, y, z) in verts]
    out = [f"hp_tunnel_vcount equ {len(verts)}", "hp_tunnel_verts:"]
    for (vx, vy, vz), (nx, ny, nz) in zip(verts, vnorms):
        out.append(f"        dc.w    {vx},{vy},{vz},{int(nx*255)},{int(ny*255)},{int(nz*255)}")
    out.append("hp_tunnel_tris:")
    out.append(f"        dc.w    {len(tris)}")
    for i0, i1, i2, mat in tris:
        out.append(f"        dc.w    {i0},{i1},{i2},{mat}")
    return "\n".join(out)

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    os.makedirs("src", exist_ok=True)
    parts = [
        "; WIELOMATERIALOWE SIATKI 256-KOLOROWE AGA (kobalt 32, zloto 64, karmazyn 96, turkus 128, chrom 224)",
        "        section fs2_meshes,data_p",
        "        even",
        export_hp_mesh("hp_coriolis", *build_coriolis_hp()),
        export_hp_mesh("hp_falcon", *build_falcon_hp()),
        export_hp_mesh("hp_lucifer", *build_lucifer_hp()),
        build_tunnel_hp(),
        "        section code,code",
    ]
    txt = "\n".join(parts) + "\n"
    open("data/hp_meshes.i", "w", encoding="utf-8").write(txt)
    open("src/hp_meshes.i", "w", encoding="utf-8").write(txt)
    print("[OK] Wygenerowano wielobarwne 256-kolorowe bryly 3D (kobalt + zloto + karmazyn + turkus + chrom)")
