"""Films with sound for src/film.asm: pictures (tools/cine.py) and sound (tools/score.py) woven into the byte stream that the kernel (tools/kernel.py) takes off the card.
A packet is one picture: 7 sectors, two TV fields.  Every byte's place in it says what it is: a latch value (sound, colour set) at a fixed moment, or a piece of the next picture.
  player(defs, zasm) -> player code, kernel, a function that makes the film for the sector it will lie at"""
import numpy as np, os, pickle, hashlib
import kernel as K
KERN_ORG = 0x8A00; K.ABASE = 0xFA7C; TOK = 1160; PIC = K.PACKET / 3546900.
def csum(b):
    e = d = 0
    for x in b: e = (e + x) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e
def build(eng, zasm, clips, sec0):
    """eng: the engine's symbols the player needs.  clips: (name, n pictures)"""
    def asm(d, secs):
        open('build/clips.inc', 'w').write('CLIPS: %s\n' % ''.join('\n db %d,%d,%d' % (s & 255, s >> 8 & 255, s >> 16) for s in secs)); open('build/film_.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in d.items()) + ' include "../src/film.asm"\n')
        b = zasm('build/film_.asm', 'film'); return b, {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}
    secs = []; s = sec0
    for way in range(3):                # all of them for the speaker, for the cassette socket, for both
        for _, n in clips: secs.append(s); s += 3 + 7 * n
    defs = dict(eng, KERN_ORG=KERN_ORG, KERN_SECS=1, KERN_SUM=0x1234, ABASE=K.ABASE); _, y = asm(defs, secs); a, b, ns = K.KINDS['HI']; key = {k: y[k] for k in ('STACK', 'ktail', 'KTAIL_T', 'slow', 'nextk')} | dict(SLOW_T=K.ENTRY_T + y['SLOW_X'])
    fc = 'build/kernel.pkl'; h = hashlib.md5(repr(key).encode() + open('tools/kernel.py', 'rb').read()).hexdigest(); old = pickle.load(open(fc, 'rb')) if os.path.exists(fc) else (0, 0)
    k = old[1] if old[0] == h else K.Kernel('HI', KERN_ORG, a, b, ns, key, TOK)
    if old[0] != h: k.sym = 0; k.rnd = 0; pickle.dump((h, k), open(fc, 'wb'))
    code = bytes(k.code); code += bytes(-len(code) % 512); assert len(code) <= 8 * 2048 and KERN_ORG + len(code) <= 0xD000, len(code); assert k.buf > 0xE600, hex(k.buf)
    pl, y2 = asm(dict(defs, KERN_SECS=len(code) // 512, KERN_SUM=csum(code)), secs); assert all(y[n] == y2[n] for n in ('ktail', 'slow', 'nextk', 'cend')) and pl[3] == 0xC3 and len(pl) <= 0xA00; return pl, code, k
def ways(q):
    """what the speaker is to play, -1, 0, 1 -> the latch's bits for the speaker (0 and 5), for the cassette socket (1 and 2: both up, one, none; the one is now this, now that, for
    nobody promises that they weigh the same), for both"""
    s = np.array([0x00, 0x01, 0x20], np.uint8)[q % 3]; c = np.where(q == 0, np.where(np.arange(q.size).reshape(q.shape) & 1, 2, 4), np.where(q > 0, 0, 6)).astype(np.uint8); return s, c, s | c
def stream(k, pics, css, q):
    """pics: n x 2048 bytes; css: n x 64 rows, 0 or 1; q: n x latches, the bits that sound (ways).  -> the clip's bytes"""
    D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {w: j for j, w in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, (c, w) in enumerate(k.layout):
        if c == 'L': lpos[order[w]] = i
    for ad, w in k.mt.items(): lpos[order[w]] = D[ad]
    assert (lpos >= 0).all(); bb = K.ABASE - k.lenb; PA = np.array([D[K.ABASE + i] for i in range(k.lena)]); PB = np.array([D[bb + i] for i in range(k.lenb)]); PN = [D[k.buf], D[k.buf + 1]]
    ln = (np.array(k.lat) - 22) // K.LINE; f1 = ln >= K.FL; row = np.clip((ln % K.FL - K.PIC) // 3, 0, 63); old = ~f1 & (row >= 44); n = len(pics)        # the bottom 20 rows change a field later
    d = np.zeros((n, k.nsec * 512), np.uint8); prev = np.concatenate([css[:1], css[:-1]]); c = np.where(old[None], prev[:, row], css[:, row]); d[:, lpos] = 0x08 | c << 4 | q; d[:, PB] = pics[:, 1408:]; d[:-1, PA] = pics[1:, :1408]; nk = np.full(n, k.org); nk[-1] = 0x8003; d[:, PN[0]] = nk & 255; d[:, PN[1]] = nk >> 8
    return pics[0, :1408].tobytes() + bytes(128) + d.tobytes()
def times(k, n):
    """when each latch write is heard, in seconds, n x latches; and the end"""
    return (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET) / 3546900., n * PIC
