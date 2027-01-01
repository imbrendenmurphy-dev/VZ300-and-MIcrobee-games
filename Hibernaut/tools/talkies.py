"""The films as they lie in the file: the kernel, the player, the top rows of each film's first picture, and the pictures, 3,584 bytes each, with the sound between the dots (tools/kernel.py says where every byte belongs)"""
import os, sys, re, pickle, hashlib, subprocess, types
import numpy as np
import kernel as Kn, cinema as Ci
from concurrent.futures import ThreadPoolExecutor
UNIT = 2048; PSECS = 7; NAMES = [n for n, _ in Ci.SHOWN]; UNITS = 24 + 1 + len(NAMES)             # the kernel three times (speaker, cassette socket, both), player, leads: then the pictures
NEED = 'r_load r_unit r_sec r_command r_sector r_token r_stop r_last r_sect r_sub joyok nofilm filmres filmsv filmat films_back dead outp'.split()
def kept(name, key, make):
    """make() again only if its key has changed"""
    f = 'build/%s.pkl' % name; key = hashlib.md5(repr(key).encode()).hexdigest()
    if os.path.exists(f):
        k, v = pickle.load(open(f, 'rb'))
        if k == key: return v
    v = make(); pickle.dump((key, v), open(f, 'wb')); return v
def read(*f): return [open(x, 'rb').read() for x in f]
def pack(a): a = a.astype(np.uint8); return a[..., 0::4] << 6 | a[..., 1::4] << 4 | a[..., 2::4] << 2 | a[..., 3::4]
def sizes(): return UNITS + -(-sum(m for _, m in Ci.SHOWN) * PSECS // 4)
def painted():
    """every film's pictures, painted again only if something they are painted from has changed"""
    foot = sorted('build/foot/' + f for f in os.listdir('build/foot') if f.endswith('.npz')); key = repr([hashlib.md5(b).hexdigest() for b in read('tools/cinema.py', 'tools/lettering.py', 'tools/Film.cs', 'tools/filmscore.py', *foot)]); f = 'build/films/key.txt'
    if not os.path.exists(f) or open(f).read() != key or not all(os.path.exists('build/films/%s.npz' % n) for n in NAMES): subprocess.check_call([sys.executable, 'tools/cinema.py']); open(f, 'w').write(key)
    return {n: np.load('build/films/%s.npz' % n) for n in NAMES}
def tracks(lat):
    """the sound, each film by itself"""
    import filmscore as Fs
    for l in Fs.SAY.values():
        for p, tx, *v in l: Fs.say(tx, *v)                                             # (the voices first: two at once would get in each other's way)
    pickle.dump(lat, open('build/lat.pkl', 'wb')); run = lambda n: subprocess.run([sys.executable, 'tools/talkies.py', n], stdout=-1, stderr=-2, text=True)
    with ThreadPoolExecutor(4) as ex:
        for o in ex.map(run, NAMES): print(o.stdout.rstrip()); assert o.returncode == 0
    return [np.load('build/snd_%s.npy' % n) for n in NAMES]
def make(at, zasm, syms, main):
    """at: the unit where it begins -> bytes"""
    z = painted(); sec = (at + UNITS) * 4; clips = ''
    for n, m in Ci.SHOWN: clips += '            dw %d\n            db %d\n' % (sec & 65535, sec >> 16); sec += m * PSECS
    row = lambda y: y * 32 + Ci.MARK_X // 4; open('build/clips.inc', 'w').write(clips); K = dict({n: main[n] for n in NEED}, KERNU=at, LEADU=at + 25, MARK0=row(Ci.MENU_Y[0] + 1), MARK1=row(Ci.MENU_Y[1] + 1), **{'C_' + n.upper(): i for i, n in enumerate(NAMES)}); open('build/film.inc', 'w').writelines('%s equ %d\n' % q for q in K.items())
    pl = zasm('src/player.asm', 'player', 0x6000); sy = syms('player'); assert len(pl) <= 0x7F0 - 40, len(pl)
    S = dict(STACK=sy['FSTACK'], ktail=sy['ktail'], KTAIL_T=sy['KTAIL_T'], slow=sy['slow'], nextk=sy['nextk'], SLOW_T=Kn.ENTRY_T + sy['SLOW_X']); Kn.ABASE = sy['ABASE']; a, b, ns = Kn.KINDS['HI']; assert ns == PSECS
    def gen(): k = Kn.Kernel('HI', sy['KERN'], a, b, ns, S, 1160); return {n: getattr(k, n) for n in 'code layout lat mt buf lena lenb org nsec tokT end slots'.split()}
    k = types.SimpleNamespace(**kept('kernel', (S, Kn.ABASE, sy['KERN'], read('tools/kernel.py')), gen)); code = bytearray(k.code); assert len(code) <= 16382 and k.buf >= 0xE800 and Kn.ABASE + k.lena <= sy['IM2VEC'], hex(k.buf)
    code += bytes(16384 - len(code)); codes = b''; assert all(code[i] == 0 for i in k.slots) and len(k.slots) > 700
    for op in (0xA1, 0xB2, 0x00):                                                         # AND C, OR D, NOP: what is heard (src/player.asm, kload)
        c = bytearray(code); e = d = 0
        for i in k.slots: c[i] = op
        for v in c[::16]: e = (e + v) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
        c[-2:] = bytes((e, d)); codes += bytes(c)
    q = kept('sound', (k.lat, read('tools/filmscore.py', 'tools/cinema.py', 'tools/fizz.py', 'tools/Quant.cs', 'tools/Weave.cs')), lambda: tracks(k.lat))
    L = [(i, v) for i, (c, v) in enumerate(k.layout) if c == 'L']; D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {w: j for j, w in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, w in L: lpos[order[w]] = i
    for ad, w in k.mt.items(): lpos[order[w]] = D[ad]
    assert (lpos >= 0).all(); bb = Kn.ABASE - k.lenb; PA = [D[Kn.ABASE + i] for i in range(k.lena)]; PB = [D[bb + i] for i in range(k.lenb)]; leads = b''; out = []; SPK = np.array([0x08, 0x09, 0x28], np.uint8)
    ln = (np.array(k.lat) - 22) // Kn.LINE; f1 = ln >= Kn.FL; row = np.clip((ln % Kn.FL - Kn.PIC) // 3, 0, 63); old = ~f1 & (row >= 44)          # (the bottom 20 rows change a field later)
    for (n, m), snd in zip(Ci.SHOWN, q):
        p = pack(z[n]['v']).reshape(m, 2048); c = z[n]['c']; before = np.concatenate([c[:1], c[:-1]]); d = np.zeros((m, PSECS * 512), np.uint8); d[:, lpos] = SPK[snd[0] % 3] | snd[1].astype(np.uint8) * 6 | np.where(old, before[:, row], c[:, row]) << 4; d[:, PB] = p[:, 1408:]; d[:-1, PA] = p[1:, :1408]
        nk = np.full(m, k.org); nk[-1] = sy['cend']; d[:, D[k.buf]] = nk & 255; d[:, D[k.buf + 1]] = nk >> 8; leads += p[0, :1408].tobytes() + bytes(UNIT - 1408); out.append(d.tobytes())
    print('films: %.0f s, player %d bytes, kernel %d bytes, waits %d T for the card' % (sum(m for _, m in Ci.SHOWN) / 25.09, len(pl), len(k.code), k.tokT)); o = codes + pl.ljust(UNIT, b'\0') + leads + b''.join(out); return o + bytes(-len(o) % UNIT)
if __name__ == '__main__':
    import filmscore; np.save('build/snd_%s.npy' % sys.argv[1], filmscore.track(sys.argv[1], pickle.load(open('build/lat.pkl', 'rb'))))
