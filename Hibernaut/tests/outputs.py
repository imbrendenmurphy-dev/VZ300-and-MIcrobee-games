"""Where the sound goes: speaker, cassette socket, both.  py tests/outputs.py [case ...]
film K NAME: the film NAME with output K: which latch bits move, is each output's sound its own track (correlation with what tools/filmscore.py wrote), how shrill is it, unfiltered      play K: the game itself, K chosen with T at the old title: tune, effects, jingle
keys, joy: title -> T (stick down) -> left, right -> fire -> title, on a copy of the card, then switched off and on: is the choice still there, and the saved game untouched?"""
import sys, os, shutil; sys.path[:0] = ['tests', 'tools']; from films import *
import wave
OUT = ('speaker', 'cassette', 'both'); BITS = (0x21, 0x06, 0x27)
def latch(o): return [int(l.split('=')[1].split()[0], 16) for l in o.split('\n') if l.startswith('write ')]
def moved(v): a = 0; [a := a | (x ^ v[0]) for x in v]; return a & 0x27
def sound(f): w = wave.open(f); return np.frombuffer(w.readframes(-1), np.int16).reshape(-1, w.getnchannels())[:, 0].astype(float), w.getframerate()
def verdict(ok): return 'ok   ' if ok else 'WRONG'
def film_(k, n):
    import fizz, pickle; os.makedirs('build/t/o', exist_ok=True); m = dict(Ci.SHOWN)[n]; fr = min(2 * m - 20, 1000); o = []; ok = True; res = []
    def one(what): return run(start(BASE) + ['poke outp %d' % k, 'poke filmat %d' % N.index(n), 'sym build/player.sym', 'until arm 400', 'listen ' + what, 'wav build/t/o/%s%d_%s.wav' % (n, k, what), 'frames %d' % (fr - 310), 'watch $6800 $69FF', *['frames 10'] * 3, 'watch off', 'frames 280', 'wavend'])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: o = list(ex.map(one, OUT[:2]))
    v = latch(o[0]); mv = moved(v) if v else -1; ok &= mv == BITS[k]; tr = np.load('build/snd_%s.npy' % n); lat = np.array(pickle.load(open('build/lat.pkl', 'rb')))
    for i, w in enumerate(OUT[:2]):
        y, r = sound('build/t/o/%s%d_%s.wav' % (n, k, w)); on = k in (i, 2); rms = y[r:].std()
        if not on: ok &= rms < 30; res.append('%s silent (%.0f)' % (w, rms)); continue
        t = (lat[None] + np.arange(m)[:, None] * 141360).ravel() / 3546894; q = fizz.played(tr[i].astype(float).ravel(), t, m * 141360 / 3546894); T = np.arange(len(y)) / r; 
        s = 2 * np.pi * np.fft.rfftfreq(len(q), 1 / fizz.R); Q = np.fft.rfft(q - q.mean()) * (s < 2 * np.pi * 3000); q = np.fft.irfft(Q / (1 + 1j * s / (2 * np.pi * 2950)) if i else Q, len(q)); a = np.fft.rfft(y - y.mean()); a[np.fft.rfftfreq(len(y), 1 / r) > 3000] = 0; y2 = np.fft.irfft(a, len(y)); best = 0
        z = y2[r:r * 7]; z = z - z.mean()
        g = np.interp(np.arange(0, r * 8) / r, np.arange(len(q)) / fizz.R, q); nf = 1 << 20; c = np.fft.irfft(np.fft.rfft(g, nf) * np.conj(np.fft.rfft(z, nf)), nf); j = int(np.abs(c[:2 * r]).argmax()); h = g[j:j + len(z)]; best = abs((h * z).sum()) / np.sqrt((h * h).sum() * (z * z).sum() + 1e-9)
        f = np.fft.rfftfreq(32768, 1 / r); X = sum(np.abs(np.fft.rfft((y[p:p + 32768] - y[p:p + 32768].mean()) * np.hanning(32768))) ** 2 for p in range(r, len(y) - 32768, 32768)) * fizz.aw(f) ** 2; u = (f > 30) & (f < 4000); e = 10 * np.log10(X[u].sum() / X[(f >= 4000) & (f <= 16000)].sum()); ok &= best > .85 and e > 10; res.append('%s: its track %.0f%%, shrill part %.1f dB under, level %.0f' % (w, best * 100, e, rms))
    return '%s film %-5s %-8s bits moved %02X   %s' % (verdict(ok), n, OUT[k], mv, '; '.join(res))
def play(k):
    from ride import VZ, F, J, R_, L; z = VZ(tag='out%d' % k); os.makedirs('build/t/o', exist_ok=True); T = 128
    for _ in range(k): z.tap(T); z('frames 30')
    z('frames 10'); z.shot('title'); a = z.peek('outp')[0]; z.begin((0, 150, 86), 1, 7, (), ()); z.poke(muson=1); res = []; ok = a == k; al = 0
    for w in OUT[:2]:
        z('listen ' + w); z('wav build/t/o/play%d_%s.wav' % (k, w)); o = z('watch $6800 $6FFF') 
        for i in range(8): z.hold((R_, L)[i % 2] | (F if i % 3 == 1 else 0) | (J if i % 4 == 2 else 0)); o += z('frames 24')
        if w == 'speaker':
            import music as M; z.poke(hlife=6); o += z('poke fan %d' % M.const()['J_' + list(M.FANS)[0].upper()]); o += z('frames 60')
        z('watch off'); z('wavend'); z.hold(0); v = latch(o); al |= moved(v) if v else 0; y, r = sound('build/t/o/play%d_%s.wav' % (k, w)); on = k in (OUT.index(w), 2); s = y[r // 2:].std(); ok &= s > 200 if on else s < 30; res.append('%s %.0f' % (w, s))
    ok &= al == BITS[k]; z.p.kill(); return '%s play %-8s bits moved %02X   level: %s   %s' % (verdict(ok), OUT[k], al, ', '.join(res), z.n)
def keys(joy):
    import ways; d = 'build/t/sdo%d' % joy; os.makedirs(d, exist_ok=True); [shutil.copy('release/' + f, d) for f in ('HIBERNAU.VZ', 'HIBERNAU.DAT')]; log = []; ok = True; B, LF, RT, FI = ('J1DOWN', 'J1LEFT', 'J1RIGHT', 'J1FIRE') if joy else ('T', 'M', 'COMMA', 'S')
    if os.path.exists('build/t/save.bin'):
        with open(d + '/HIBERNAU.DAT', 'r+b') as f: f.seek(18 * 2048); f.write(open('build/t/save.bin', 'rb').read()[:1024])
    was = open(d + '/HIBERNAU.DAT', 'rb').read()
    def on(want):
        z = ways.V('out%d' % joy, ['joyif split', *BASE], d); z('sdsave on'); z('until films_go 3000'); v = z.peek('outp'); log.append('on: %d' % v); nonlocal ok; ok &= v == want; z('frames 60'); z.tap(FI); z.film('title'); return z
    def off(z): log.extend(q for q in z.log if q[:2] != 'ok'); z.p.stdin.write('quit\n'); z.p.stdin.flush(); z.p.wait(20)
    def at(z, n): z.film(n, 100)
    z = on(0); z.tap(B); at(z, 'out0'); z.tap(RT); at(z, 'out1'); z.tap(RT); at(z, 'out2'); z.tap(RT); at(z, 'out0'); z.tap(LF); at(z, 'out2'); z.tap(LF); at(z, 'out1'); z.tap(FI); z('until films_go 600'); z.film('title', 60); log.append('kept: %d' % z.peek('outp')); off(z)
    now = open(d + '/HIBERNAU.DAT', 'rb').read(); df = [i for i in range(len(now) // 512) if now[i * 512:i * 512 + 512] != was[i * 512:i * 512 + 512]]; ok &= df == [74]; log.append('sectors written: %s' % df)
    z = on(1); z.tap(B); at(z, 'out1'); z.tap(RT); at(z, 'out2'); z.tap(FI); z('until films_go 600'); z.film('title', 60); off(z); z = on(2); z.tap(FI); z.film('menu', 40); z.tap(FI); z.playing(); off(z)
    ok &= not any('WRONG' in q or 'NOT' in q or 'CRASH' in q for q in log); return '%s %s   %s' % (verdict(ok), ('keys', 'stick')[joy], '; '.join(log))
CASES = ['film %d %s' % (k, n) for n in ('out0', 'out1', 'out2') for k in (int(n[3]),)] + ['film %d %s' % (k, n) for n in ('title', 'intro') for k in range(3)] + ['play 0', 'play 1', 'play 2', 'keys', 'joy']
def case(c): c = c.split(); return film_(int(c[1]), c[2]) if c[0] == 'film' else play(int(c[1])) if c[0] == 'play' else keys(c[0] == 'joy')
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '-': print(case(sys.argv[2])); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex: [print(o, flush=True) for o in ex.map(lambda c: subprocess.run([sys.executable, 'tests/outputs.py', '-', c], stdout=-1, stderr=-2, text=True).stdout.strip()[-900:], sys.argv[1:] or CASES)]
