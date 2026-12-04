"""lz.py - the packer for rooms and sprites (the Z80 side is unlz in src/engine.asm)

  00-7F  that + 1 bytes follow
  80-BF  copy (n & 3F) + 3 bytes from 1-byte offset back     C0-FE  the same, 2-byte offset
  FF     end"""


def pack(data):
    data = bytes(data); n = len(data); out = bytearray(); lit = bytearray(); i = 0; seen = {}

    def flush():
        while lit:
            out.append(min(128, len(lit)) - 1); out.extend(lit[:128]); del lit[:128]

    def note(p):
        if p + 3 <= n: seen.setdefault(data[p:p + 3], []).append(p)

    def best(i):
        b = (0, 0, 0)
        for j in reversed(seen.get(data[i:i + 3], ())[-400:]):
            l = 3
            while l < 66 and i + l < n and data[j + l] == data[i + l]: l += 1
            o = i - j; cost = 2 if o < 256 else 3
            if o >= 256 and l > 65: l = 65              # (FF is the end)
            if l - cost > b[0]: b = (l - cost, l, o)
        return b

    while i < n:
        g, l, o = best(i)
        if g > 0 and i + 1 < n:                         # would waiting one byte do better?
            note(i); g2 = best(i + 1)[0]; seen[data[i:i + 3]].pop() if i + 3 <= n else None
            if g2 > g + 1: g = 0
        if g > 0:
            flush(); out += bytes((0x80 + l - 3, o)) if o < 256 else bytes((0xC0 + l - 3, o & 255, o >> 8))
            for k in range(l): note(i + k)
            i += l
        else: note(i); lit.append(data[i]); i += 1
    flush(); out.append(0xFF)
    assert unpack(out)[0] == data
    return bytes(out)


def unpack(s, i=0):
    out = bytearray()
    while True:
        c = s[i]; i += 1
        if c == 0xFF: return bytes(out), i
        if c < 0x80: out += s[i:i + c + 1]; i += c + 1; continue
        o = s[i]; i += 1
        if c & 0x40: o |= s[i] << 8; i += 1
        for k in range((c & 0x3F) + 3): out.append(out[-o])
