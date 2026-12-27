"""The streamed show: does the speaker play what was made?  Is it looked at evenly (a look is due every 184 T)?  Are pictures left out?  On three kinds of card.  And a sheet of the whole round, as the screen shows it -> build/t/show.png
py tests/show.py [sound | sheet]      (method: HADAL's tests/sound.py)"""
import sys, os, re, wave, threading, functools, bisect, collections, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, glob, speaker as S
from concurrent.futures import ThreadPoolExecutor
SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_show.sym') if len(l.split()) == 2}; LINE = re.compile(r'write 68\w\w=(\w\w) pc=(\w+) \S* frame (\d+) line (\d+) t (\d+)'); SEC = 6
NM = sorted((a, n) for n, a in SY.items() if a >= 0xE000); near = lambda a: '%X' % a if a < 0xE000 else (lambda q: '%s+%d' % (q[1], a - q[0]))(NM[bisect.bisect_right([v for v, _ in NM], a) - 1])
CARDS = dict(plain=['sdlat 6000 500', 'joyif split'], pieces=['sdlat 6000 500', 'sdfrag 5', 'joyif noise'], slow=['sdlat 12000 900', 'joyif bus'], sc=['sdtype sc', 'joyif zeros'])
def at(z, n, k=1): return z.peek('$%X' % SY[n], k)
def low(v): X = np.fft.rfft(v); f = np.fft.rfftfreq(len(v), 1 / S.FS); return np.fft.irfft(X * ((f < 3000) & (f > 90)), len(v))
LOCK = threading.Lock()
@functools.lru_cache(None)
def made_(strip): y = np.load(max(glob.glob('build/snd_%s_*.npy' % strip), key=os.path.getmtime)) % 3 - 1.; k = {'out': 384, 'burn': 384, 'carry': 384}.get(strip); y = np.concatenate([y, y[-k * 768:] if k else y[:0]]); y = low(y[:len(y) // 2 * 2]); L = 1 << int(np.ceil(np.log2(len(y) + 20000))); return y, L, np.fft.rfft(y, L)
def made(strip):
    """what the speaker is given, 90 to 3000 Hz, and (its last page goes on once more)"""
    with LOCK: return made_(strip)
def sound(q):
    card, strip, wait = q; z = bot.VZ(*CARDS[card]); nm = 'build/t/sh_%s_%s_%d' % (card, strip, wait)
    if strip == 'test': z.title(); z('tap O 5'); z('frames 60'); [z.tap('D', 4, 12) for _ in range(3)]; z.tap('F', 4, 30)                # the sound page's last test
    elif strip != 'round':                                                                  # an ending, from the test room
        z.title(); z.door(); z.tap('L', 4, 8); z.tap('D', 4, 8); [z.tap('R', 4, 8) for _ in range(2 + ('out', 'burn', 'carry').index(strip))]; z.tap('F', 4, 30)
    z('frames %d' % (wait * 50 + 1)); z('snowreset'); l0 = at(z, 'rlate')[0]; z('wav %s.wav' % nm); z('frames %d' % (SEC * 50)); z('wavend'); l1 = at(z, 'rlate')[0]; z('watch 0x6800 0x6FFF'); o = z('frames 24'); z('watch off'); snow = z('snow').strip()[:60]; err = z.peek('errors')[0]; z.p.kill()
    w = wave.open(nm + '.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(-1), np.int16).astype(float)[::w.getnchannels()]; y, Ls, F = made(strip)
    t = np.arange(int(len(x) / sr * S.FS)) / S.FS * sr; e = S.edge(x, sr); u = np.interp(t, np.arange(len(x)), x); u = low(u[:len(u) // 2 * 2]); r = []; best = []
    C = [abs(np.fft.irfft(F * np.conj(np.fft.rfft(u[i:i + 19270], Ls)), Ls)).astype(np.float32) for i in range(0, len(u) - 19270, 19270)]; P0 = int(np.argmax(sum(c[19270 * i:19270 * i + len(y) - 19270 * len(C)] for i, c in enumerate(C))))      # all seconds together: where in what was made (one alone may be a bar that comes back)
    for i, c in enumerate(C):                                                             # then second by second: how late, and how alike
        i *= 19270; k = u[i:i + 19270]; b = max(0, P0 + i - 200); p = b + int(np.argmax(c[b:b + 400])); best.append(p - i); g = []
        for a in range(0, 19270 - 1927, 1927):                                            # (some looks more or less late is not noise: lined up every tenth of a second)
            v = k[a:a + 1927]; j = [(abs(np.corrcoef(v, y[p + a + d:p + a + d + 1927])[0, 1]) if 0 <= p + a + d < len(y) - 1927 and y[p + a + d:p + a + d + 1927].std() > 0 and v.std() > 0 else 0) for d in range(-10, 11)]; g.append(max(j))
        r.append(np.median(g))
    T = [((int(c) * 310 + int(d)) * 228 + int(e_), int(p_, 16)) for _, p_, c, d, e_ in LINE.findall(o)]; d = np.diff([v[0] for v in T]); bad = collections.Counter('%s -> %s' % (near(a[1]), near(b[1])) for a, b in zip(T, T[1:]) if b[0] - a[0] > 300)
    ok = min(r) > .7 and e.max() < -9 and (l1 - l0) % 256 <= 3 * (card == 'pieces') and err == 0 and max(best) - min(best) < 60 and (not bad or card == 'pieces')      # (pieces: a break every 160K, far worse than any card in use)
    return '%s %-7s %-6s at %3d s: like what was made %.2f..%.2f, slips %d looks; over 4 kHz %.1f dB; a look every %.1f T (%.0f to %.0f), over 300 T: %d %s; late pictures %d, errors %d; %s' % ('ok    ' if ok else 'WRONG ', card, strip, wait, min(r), max(r), max(best) - min(best), e.max(), d.mean(), d.min(), d.max(), sum(bad.values()), dict(bad.most_common(3)), l1 - l0, err, snow)
def sheet(p):
    a, n, step = p; z = bot.VZ(); z('frames %d' % (a * 50 - 60)) if a else None; o = []
    for i in range(n): f = 'sh%03d' % (a + i * step); z.shot(f); o.append(f); z('frames %d' % (50 * step))
    z.p.kill(); return o
if __name__ == '__main__':
    w = sys.argv[1:] or ['sound', 'sheet']; J = []      # ('sound 1/2', 'sound 2/2': half of them each)
    if 'sound' in w: J += [('plain', 'round', t) for t in (3, 26, 46, 120, 200, 240)] + [('pieces', 'round', t) for t in (12, 90)] + [('slow', 'round', t) for t in (12, 90)] + [('sc', 'round', 30)] + [('plain', n, t) for n, t in (('out', 25), ('out', 48), ('burn', 9), ('burn', 24), ('carry', 11), ('carry', 44), ('test', 9), ('test', 24))] + [('slow', 'test', 30)]
    J = J[int(w[1][0]) - 1::2] if len(w) > 1 and '/' in w[1] else J
    with ThreadPoolExecutor(5) as ex:
        a = [ex.submit(sound, q) for q in J]; b = [ex.submit(sheet, (t, 11, 4)) for t in range(0, 264, 44)] if 'sheet' in w else []
        for q in a: print(q.result(), flush=True)
        if b: import subprocess; subprocess.check_call([sys.executable, 'tools/sheet.py', 'build/t/show.png', '8', *['build/t/%s.png' % f for q in b for f in q.result()]])
