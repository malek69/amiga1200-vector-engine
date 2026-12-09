#!/usr/bin/env python3
import math, struct, random

def make_sample_bass(length=2048):
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = math.exp(-2.0 * t) * min(1.0, i / 30.0)
        val = 0.72 * math.sin(2 * math.pi * 8 * t) + 0.28 * math.sin(2 * math.pi * 16 * t)
        buf[i] = int(max(-115, min(115, val * env * 115))) & 0xff
    return bytes(buf)

def make_sample_pad(length=4096):
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = min(1.0, i / 350.0) * (1.0 - 0.25 * t)
        v = (math.sin(2 * math.pi * 16 * t) + 0.75 * math.sin(2 * math.pi * 16.07 * t) + 0.5 * math.sin(2 * math.pi * 24 * t)) / 2.25
        buf[i] = int(max(-85, min(85, v * env * 85))) & 0xff
    return bytes(buf)

def make_sample_lead(length=2048):
    buf = bytearray(length)
    for i in range(length):
        t = i / length
        env = math.exp(-1.4 * t) * min(1.0, i / 20.0)
        v = 0.75 * math.sin(2 * math.pi * 16 * t) + 0.25 * math.sin(2 * math.pi * 32 * t)
        buf[i] = int(max(-95, min(122, v * env * 122))) & 0xff
    return bytes(buf)

def make_sample_kick(length=1536):
    buf = bytearray(length)
    phase = 0.0
    for i in range(length):
        t = i / length
        freq = 150.0 * math.exp(-9.5 * t) + 40.0
        phase += 2 * math.pi * freq / 8287.0
        env = math.exp(-4.8 * t)
        buf[i] = int(max(-120, min(120, math.sin(phase) * env * 120))) & 0xff
    return bytes(buf)

def make_sample_snare(length=1536):
    rng = random.Random(42)
    buf = bytearray(length)
    lp = 0.0
    for i in range(length):
        t = i / length
        env = math.exp(-7.5 * t)
        noise = rng.uniform(-1.0, 1.0)
        lp = 0.65 * lp + 0.35 * noise
        tone = 0.35 * math.sin(2 * math.pi * 180.0 * i / 8287.0)
        buf[i] = int(max(-105, min(105, (lp * 0.75 + tone) * env * 105))) & 0xff
    return bytes(buf)

def build_mod(out_path):
    samples = [
        ("sub_bass", make_sample_bass(),  56, 0, 0),
        ("warm_pad", make_sample_pad(),   54, 1024, 3072),
        ("mel_lead", make_sample_lead(),  64, 0, 0),
        ("kick_808", make_sample_kick(),  60, 0, 0),
        ("snare_lp", make_sample_snare(), 48, 0, 0),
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

    seq = [0, 1, 2, 1] * 4
    header[950] = len(seq)
    header[951] = 127
    header[952:952+len(seq)] = bytes(seq)
    header[1080:1084] = b"M.K."

    C1, D1, E1, F1, G1, A1 = 856, 762, 678, 640, 570, 508
    C2, D2, E2, F2, G2, A2 = 428, 381, 339, 320, 285, 254
    C3, D3, E3 = 214, 190, 170

    patterns = bytearray()
    for pat in range(3):
        for row in range(64):
            b_notes = [A1, A1, F1, F1, C1, C1, G1, G1] if pat != 2 else [F1, F1, G1, G1, A1, A1, E1, E1]
            b_per = b_notes[(row // 8) % 8] if (row % 4 in (0, 2, 3)) else 0
            b_smp = 1 if b_per else 0

            p_notes = [A2, F2, C2, G2]
            p_per = p_notes[(row // 16) % 4] if (row % 16 == 0) else 0
            p_smp = 2 if p_per else 0

            if pat == 0:
                mel = [A2, 0, C3, E3, 0, D3, C3, A2]
            elif pat == 1:
                mel = [F2, 0, A2, C3, E3, 0, D3, C3]
            else:
                mel = [E3, D3, C3, A2, G2, A2, C3, E3]
            m_per = mel[(row // 2) % 8] if (row % 2 == 0) else 0
            m_smp = 3 if m_per else 0

            if row % 8 == 4:
                d_per, d_smp = C2, 5
            elif row % 4 == 0:
                d_per, d_smp = C2, 4
            else:
                d_per, d_smp = 0, 0

            for smp, per in ((b_smp, b_per), (p_smp, p_per), (m_smp, m_per), (d_smp, d_per)):
                if row == 0 and smp == 1:
                    eff, arg = 0x0f, 0x05
                else:
                    eff = 0x0c if per else 0x00
                    arg = 0x40 if per else 0x00
                patterns += bytes([(smp & 0xf0) | ((per >> 8) & 0x0f), per & 0xff, ((smp & 0x0f) << 4) | eff, arg])

    with open(out_path, "wb") as f:
        f.write(header)
        f.write(patterns)
        for _, data, _, _, _ in samples:
            f.write(data)
    print(f"[OK] Wygenerowano 4-kanalowy utwor scenowy .MOD ({out_path})")

if __name__ == "__main__":
    build_mod("assets/demo_track.mod")
