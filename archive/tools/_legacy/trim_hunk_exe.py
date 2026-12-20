import struct

def trim_2d_demo_exe(raw_bytes, max_h0_bytes=99999999, vol=0x001e):
    raw = bytearray(raw_bytes)
    idx = raw.find(b"\x3b\x7c\x00\x36\x00\xa8")
    if idx != -1:
        raw[idx+2:idx+4] = struct.pack(">H", vol)
        raw[idx+8:idx+10] = struct.pack(">H", vol)
    return bytes(raw)
