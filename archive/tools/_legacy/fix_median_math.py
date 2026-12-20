p = "/home/malek69/amiga1200-vector-engine/tools/run_orig_median_640x480.py"
t = open(p).read()

# 1. Ostry detal dla napisow koncowych i poczatkowych figur (area >= 6.0, eps = 1.4..2.0)
t = t.replace("cv2.contourArea(cnts[i]) < 24.0", "cv2.contourArea(cnts[i]) < 6.0")
t = t.replace("for eps in (2.6, 3.4, 4.4):", "for eps in (1.4, 1.8, 2.3):")
t = t.replace("if vt <= 1400 or eps == 4.4: break", "if vt <= 2100 or eps == 2.3: break")

# 2. Prawdziwe wycinki czerwonego slonca (cwiartki / polowki zamiast minEnclosingCircle!)
old_red = """    if np.any(red_m):
        rcnts, _ = cv2.findContours(red_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c in rcnts:
            if cv2.contourArea(c) < 20.0: continue
            (cx, cy), rad = cv2.minEnclosingCircle(c)
            cx_a, cy_a, rx_a, ry_a = cx * sx + ox, cy * sy + oy, rad * sx, rad * sy
            pts32 = list()
            for k in range(32):
                ang = (2.0 * np.pi * k) / 32.0
                pt = (max(0, min(639, int(round(cx_a + rx_a * np.cos(ang))))), max(0, min(479, int(round(cy_a + ry_a * np.sin(ang))))))
                if not pts32 or pts32[-1] != pt: pts32.append(pt)
            while len(pts32) >= 3 and next(iter(pts32)) == pts32[-1]: pts32.pop()
            if len(pts32) >= 3: dp.append((2, tuple(pts32)))"""

new_red = """    if np.any(red_m):
        rcnts, rhr = cv2.findContours(red_m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if rhr is not None:
            for i in range(len(rcnts)):
                if cv2.contourArea(rcnts[i]) < 12.0: continue
                d, par = 0, int(rhr.item(0, i, 3))
                while par != -1: d += 1; par = int(rhr.item(0, par, 3))
                m = snap_poly(rcnts[i], 1.3)
                if len(m) >= 3: dp.append((3 if (d & 1) else 2, m))"""

assert old_red in t, "Nie znaleziono bloku red_m"
t = t.replace(old_red, new_red, 1)
open(p, "w").write(t)
print("OK: zaktualizowano matematyke cwiartek slonca i napisow koncowych!")
