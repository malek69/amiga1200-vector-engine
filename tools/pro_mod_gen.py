#!/usr/bin/env python3
import math, struct, random

def make_sample_bass(length=2048):
    # Miekki, gleboki bas syntezatorowy (sinus + 2. harmoniczna z obwiednia)
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = math.exp(-2.2 * t) * min(1.0, i / 40.0)
        val = 0.75 * math.sin(2 * math.pi * 8 * t) + 0.25 * math.sin(2 * math.pi * 16 * t)
        s = int(max(-110, min(110, val * env * 110)))
        buf[i] = s & 0xff
    return bytes(buf)

def make_sample_pad(length=4096):
    # Cieply, miekki pad akordowy (odstrojone sinusy -zero ostrych piskow!)
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = min(1.0, i / 400.0) * (1.0 - 0.3 * t)
        v = (math.sin(2 * math.pi * 16 * t) +
             0.7 * math.sin(2 * math.pi * 16.08 * t) +
             0.5 * math.sin(2 * math.pi * 24 * t)) / 2.2
        s = int(max(-85, min(85, v * env * 85)))
        buf[i] = s & 0xff
    return bytes(buf)

def make_sample_lead(length=2048):
    # Miekki lead typu flet/dzwonek z szybkim wygaszaniem
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = math.exp(-4.5 * t) * min(1.0, i / 25.0)
        v = 0.8 * math.sin(2 * math.pi * 16 * t) + 0.2 * math.sin(2 * math.pi * 32 * t)
        s = int(max(-90, min(90, v * env * 90)))
        buf[i] = s & 0xff
    return bytes(buf)

def make_sample_kick(length=1536):
    # Gleboka stopa 808 (opadajaca czestotliwosc sinusa)
    buf = bytearray(length)
    phase = 0.0
    for i in range(length):
        t = i / length
        freq = 140.0 * math.exp(-9.0 * t) + 38.0
        phase += 2 * math.pi * freq / 8287.0
        env = math.exp(-5.0 * t)
        s = int(max(-115, min(115, math.sin(phase) * env * 115)))
        buf[i] = s & 0xff
    return bytes(buf)

def build_mod(out_path):
    samples = [
        ("sub_bass", make_sample_bass(), 52, 0, 0),
        ("warm_pad", make_sample_pad(),  36, 1024, 3072),
        ("soft_arp", make_sample_lead(), 40, 0, 0),
        ("kick_808", make_sample_kick(), 56, 0, 0),
    ]
    header = bytearray(1084)
    header[0:20] = b"AETHER VECTOR 3D    "
    for idx, (name, data, vol, rep_st, rep_len) in enumerate(samples):
        off = 20 + idx * 30
        header[off:off+22] = name.encode("ascii").ljust(22, b"\x00")
        struct.pack_into(">H", header, off+22, len(data) // 2)
        header[off+24] = 0
        header[off+25] = vol
        struct.pack_into(">H", header, off+26, rep_st // 2)
        struct.pack_into(">H", header, off+28, max(1, rep_len // 2))

    header[950] = 4 # song length
    header[951] = 127
    header[952:956] = bytes([0, 1, 0, 1])
    header[1080:1084] = b"M.K."

    # Okresy ProTracker (niskie, cieple rejestry C-1..G-2 - brak wysokich piskow!)
    C1, D1, E1, F1, G1, A1 = 856, 762, 678, 640, 570, 508
    C2, D2, E2, G2, A2 = 428, 381, 339, 285, 254

    patterns = bytearray()
    for pat in range(2):
        for row in range(64):
            # Kan 0: Bas
            b_notes = [A1, A1, F1, F1, C1, C1, G1, G1] if pat == 0 else [F1, F1, G1, G1, A1, A1, E1, E1]
            b_per = b_notes[(row // 8) % 8] if (row % 4 in (0, 2)) else 0
            b_smp = 1 if b_per else 0

            # Kan 1: Cieply pad co 16 krokow
            p_notes = [A2, F2 := 320, C2, G2]
            p_per = p_notes[(row // 16) % 4] if (row % 16 == 0) else 0
            p_smp = 2 if p_per else 0

            # Kan 2: Delikatne arpeggio
            arp = [A2, C2, E2, G2, E2, C2]
            a_per = arp[row % 6] if (row % 2 == 0) else 0
            a_smp = 3 if a_per else 0

            # Kan 3: Stopa 808 na 0, 4, 8, 12...
            k_per = C2 if (row % 4 == 0) else 0
            k_smp = 4 if k_per else 0

            for smp, per in ((b_smp, b_per), (p_smp, p_per), (a_smp, a_per), (k_smp, k_per)):
                b0 = (smp & 0xf0) | ((per >> 8) & 0x0f)
                b1 = per & 0xff
                b2 = (smp & 0x0f) << 4
                b3 = 0
                patterns += bytes([b0, b1, b2, b3])

    with open(out_path, "wb") as f:
        f.write(header)
        f.write(patterns)
        for _, data, _, _, _ in samples:
            f.write(data)
    print(f"[OK] Wygenerowano miekki, basowy utwor .MOD ({out_path})")

if __name__ == "__main__":
    build_mod("assets/demo_track.mod")
