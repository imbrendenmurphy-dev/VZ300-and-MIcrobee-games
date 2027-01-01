"""Every jingle as the game plays it (build/t/m/NAME.wav): how much of the sound lies on the written notes (a perfect speaker: about 90%); then the blips at the title, in the opening film and in three fights.   py tests/jingles.py"""
import sys, re, wave, os, subprocess, numpy as np; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import music as M
if len(sys.argv) < 2:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print(o.stdout.strip()[-400:], flush=True) for o in ex.map(lambda n: subprocess.run([sys.executable, 'tests/jingles.py', n], stdout=-1, stderr=-2, text=True), [*M.FANS, 'title', 'film', 'fight0', 'fight1', 'fight2'])]
    sys.exit()
from ride import *; n = sys.argv[1]; os.makedirs('build/t/m', exist_ok=True); w = 'build/t/m/%s.wav' % n; z = VZ(tag='j_' + n); BL = {l.split()[1]: int(l.split()[0], 16) for l in open('build/blip.sym') if len(l.split()) == 2}
if n in M.FANS:
    z.begin((0, 150, 86), 1, 7, (), ()); z.poke(muson=0); z('frames 30'); sp, a, b = M.voices(n); st = round(sp / 50.18 / M.UNIT) * M.UNIT; f = int(sum(l for _, l in a) * st * 50.18)
    z.many(['poke fan %d' % M.const()['J_' + n.upper()], 'until pl_step 100', 'wav ' + w, 'frames %d' % (f + 3), 'wavend']); q = wave.open(w); r = q.getframerate(); d = np.frombuffer(q.readframes(-1), np.int16).reshape(-1, q.getnchannels())[:, 0].astype(float); N = 4096; on = []
    def at(v, t):
        for m, l in v:
            if t < l: return m
            t -= l
        return 0
    for i in range(0, len(d) - N, 1024):
        ns = {at(v, x / r / st) for v in (a, b) for x in (i + N // 4, i + N * 3 // 4)} - {0}; x = d[i:i + N]
        if ns and x.std() > 60:
            X = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(N))) ** 2; h = np.fft.rfftfreq(N, 1 / r); u = (h > 50) & (h < 4000); g = np.zeros(len(h), bool)
            for m in ns:
                for k in range(1, 40): g |= np.abs(h - k * 440 * 2 ** ((m - 69) / 12)) < 22
            on.append(X[g & u].sum() / X[u].sum())
    print('%-7s %4.1f s, %2.0f%% of the sound on the written notes; and the game goes on: %s' % (n, f / 50.18, 100 * np.mean(on), bool(z.on())))
else:
    if n == 'film': z.tap(F); z('until film 400')
    if n[:5] == 'fight':
        i = int(n[5]); r = [k for k in range(8) if REG[k].boss and REG[k].boss[0] == i][0]; z.begin((r, *REG[r].cradles[0]), 255 & ~(1 << HULL), 1023, (), ()); z.poke(goto=3); z('until OF_FIGHT 600'); z('frames 300'); z.talk(); z('frames 60')
    z.many(['wav ' + w, 'tmark nfields', 'tbusy $%04X $%04X' % (BL['blplay'], BL['out'])])
    for _ in range(16): z.poke(hlife=6); z('frames 50')
    z('wavend'); z.shot('end'); print('%-7s tune %d; pictures %s | blips %s' % (n, z.peek('musong')[0], z('tstats').splitlines()[0][18:60], ' '.join(re.findall(r'p\d+:\d+%', z('tbusystats'))[:3])))
z.p.kill()
