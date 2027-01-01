"""The films with sound: which shots, in what order.  Pictures are drawn once and kept (build/cine_NAME.npz) until their scenes change.   py tools/cine.py [name ...]: a sheet of each (build/cine_NAME.png) and how clean the sound is"""
import numpy as np, os, sys, hashlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import easel, reel, score, scenes1, scenes2, scenes3, scenes4, scenes5, scenes6, scenes7, scenes8
FILMS = [('title', scenes1.SHOTS), ('mapmaker', scenes2.MAPMAKER), ('ages', scenes2.AGES), ('deep', scenes3.DEEP), ('night', scenes3.NIGHT),        # the first four are shown in turn when nobody plays; the fifth begins a new game
         ('glass', scenes4.GLASS), ('eyes', scenes4.EYES), ('ear', scenes4.EAR), ('lung', scenes4.LUNG), ('heart', scenes4.HEART_), ('hand', scenes4.HAND), ('dream', scenes4.DREAM),        # in the middle of the game (src/dung.asm: cut)
         ('sleep', scenes5.SLEEP), ('gently', scenes5.GENTLY), ('badly', scenes5.BADLY),
         # the flights over the land, between the first four (src/ov_title.asm)
         ('green', scenes6.GREEN), ('grey', scenes6.GREY), ('crown', scenes6.CROWN), ('gone', scenes6.GONE),
         ('voices', scenes7.VOICES),        # the sound test's (src/ov_sound.asm)
         *scenes8.RIDES]        # the bird's, 64 of them (src/ov_away.asm)
MAIN = len(FILMS) - len(scenes8.RIDES)
def tune(i): n, s = FILMS[i]; return (n if n[:5] != 'ride_' else 'ride_' + scenes8.AGES[int(n[5])]), s        # (the sixteen of an age have one sound)

def clips(): return [(n, sum(c for _, c in s)) for n, s in FILMS]
def _one(k): i, j, f = k; fn, n = FILMS[i][1][j]; I, c = fn(f, n); I = I.astype(np.uint8); return (I[:, 0::4] << 6 | I[:, 1::4] << 4 | I[:, 2::4] << 2 | I[:, 3::4]).tobytes(), np.broadcast_to(np.asarray(c, np.uint8), 64).tobytes()
def _group(part, names, more=(), which=None):
    """the pictures of some of the films, kept until what draws them changes"""
    key = hashlib.md5(b''.join(open('tools/%s.py' % n, 'rb').read() for n in names) + b''.join(open(f, 'rb').read() for f in more) + easel.stamp()).hexdigest(); w = [i for i, (n, s) in enumerate(FILMS) if n in (which or (FLY if part else [q for q, _ in FILMS[:MAIN - 5]]))]; n = sum(c for i in w for _, c in FILMS[i][1]); fn = 'build/cine%s.npz' % (part or '')
    if os.path.exists(fn):
        z = np.load(fn)
        if str(z['key']) == key and int(z['n']) == n: return z['p'], z['c']
    with Pool(6) as p: o = p.map(_one, [(i, j, f) for i in w for j, (_, k) in enumerate(FILMS[i][1]) for f in range(k)], 12)
    P = np.frombuffer(b''.join(a for a, _ in o), np.uint8).reshape(-1, 2048); C = np.frombuffer(b''.join(b for _, b in o), np.uint8).reshape(-1, 64); np.savez_compressed(fn, p=P, c=C, key=key, n=len(P)); return P, C
FLY = ('green', 'grey', 'crown', 'gone')
def pictures():
    assert [n for n, _ in FILMS[MAIN - 5:MAIN - 1]] == list(FLY); easel.prepare(); a = _group(False, ('brush', 'scenes1', 'scenes2', 'scenes3', 'scenes4', 'scenes5', 'giant')); b = _group(6, ('brush', 'scenes6', 'sprites'), ('build/land.npz',)); c = _group(7, ('brush', 'scenes7', 'music'), which=('voices',)); d = _group(8, ('brush', 'scenes6', 'scenes8', 'sprites'), ('build/land.npz',), which=[n for n, _ in scenes8.RIDES]); return tuple(np.concatenate([a[i], b[i], c[i], d[i]]) for i in (0, 1))
def sound(k, i):
    n = clips()[i][1]; t, end = reel.times(k, n); f = t.ravel(); g = np.diff(np.append(f, end)); return f, score.render(*tune(i), f + g / 2), end
def edge(k, i):
    """how far what is shrill (over 4 kHz, to 16, as the ear weighs it) lies under the rest: out of the speaker, out of a VZ200's cassette output, out of a VZ300's (which has a filter)"""
    import fizz; t, q, end = sound(k, i); N = 65536; f = np.fft.rfftfreq(N, 1 / fizz.R); w = fizz.aw(f) ** 2; o = []
    for out in (score.speaker, score.cassette): x = fizz.played(out(q), t, end); x = x[:len(x) // N * N].reshape(-1, N); p = ((np.abs(np.fft.rfft(x - x.mean(1, keepdims=True), axis=1)) ** 2) * w).sum(0); o.append(10 * np.log10(p[f < 4000].sum() / p[f >= 4000].sum()))
    p = p * score.socket(f) ** 2; o.append(10 * np.log10(p[f < 4000].sum() / p[f >= 4000].sum()))
    return q, o
def _snd(j):
    q, o = edge(*j); assert o[0] >= 10 <= o[2] and o[1] >= 8, 'the sound of %s is shrill: speaker %.2f, VZ200 socket %.2f, VZ300 socket %.2f dB: 10, 8 and 10 are needed' % (tune(j[1])[0], *o)
    return q
def body(k):
    P, C = pictures(); o = []; a = 0
    T = [tune(i)[0] for i in range(len(FILMS))]; one = sorted(set(map(T.index, T)))
    with Pool(4) as p: got = dict(zip(one, p.map(_snd, [(k, i) for i in one], 1)))
    snd = [got[T.index(t)] for t in T]
    for (_, n), q in zip(clips(), snd): o.append(reel.stream(k, P[a:a + n], C[a:a + n], q.reshape(n, -1))); a += n
    return b''.join(o)
if __name__ == '__main__':
    import pickle, fizz, wave; from PIL import Image; k = pickle.load(open('build/kernel.pkl', 'rb'))[1]
    for i, (n, s) in enumerate(FILMS):
        if n[:5] == 'ride_' and n[6:] != '01': continue
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        t, q, end = sound(k, i); g = (np.arange(int(end * fizz.R)) + .5) / fizz.R; out = score.cassette if os.environ.get('TAPE') else score.speaker; pl = fizz.played(out(q), t, end); d = fizz.seconds(pl, out(score.render(*tune(i), g)).astype(float)); d = d[:, 0] - d[:, 1]; w = pl[:len(pl) // 3 * 3].reshape(-1, 3).mean(1); f = wave.open('build/t/f/%s.wav' % n, 'wb'); f.setparams((1, 2, fizz.R // 3, 0, 'NONE', '')); f.writeframes((w * 12000).astype('<i2').tobytes()); f.close()
        print('%-9s %5.1f s   sound over fizz: median %2.0f dB, worst second %2.0f (%d)   silent %.0f%%' % (n, end, np.median(d), d.min(), d.argmin(), 100 * (q == 0).mean()))
