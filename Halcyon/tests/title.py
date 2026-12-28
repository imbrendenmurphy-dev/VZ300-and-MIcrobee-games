"""Switched on: the rope, the title, S: the sound test, each way out (what does the speaker play, what the cassette socket?), kept after switching off, space and N.   py tests/title.py"""
import subprocess, sys, os, re, wave, numpy as np; from concurrent.futures import ThreadPoolExecutor
HEAD = ['sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'crash $7800', 'sd build/t/sd_%s', 'vz release/HALCYON.VZ']; T = 'build/t/'
def level(f):
    try: w = wave.open(f)
    except Exception: return 0.
    a = np.frombuffer(w.readframes(-1), np.int16).astype(float); w.close(); return 0. if len(a) < 99 else float(np.abs(np.diff(a)).mean())
tap = lambda k, n=6: ['down ' + k, 'frames %d' % n, 'up ' + k]
def rec(nm, n): return ['wav %s%s.wav' % (T, nm), 'taperec %s%s_c.wav' % (T, nm), 'frames %d' % n, 'wavend', 'taperecend']
def ev(nm): return ['peek $7A00 10', 'screen %stt_%s.png 1' % (T, nm)]
def run(nm, s):
    s = [q.replace('%s', nm) if 'sd_%s' in q else q for q in HEAD] + s + ['snow', 'sdhits']; open(T + 'tt_%s.txt' % nm, 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', T + 'tt_%s.txt' % nm], stdout=-1, stderr=-2, text=True).stdout; open(T + 'tt_%s.log' % nm, 'w').write(r); return r
def pk(r): return [[int(v, 16) for v in m.split()] for m in re.findall(r'7A00:((?: [0-9A-Fa-f]{2})+)', r)]
def parts():
    sel = lambda q: tap('SPACE') + ['frames 60'] + tap('S') + ['frames 40'] + tap(q) + ['frames 60']                                  # from the rope to the title, to the test, to way q
    P = {}
    for q in '123': P['way' + q] = ['frames 300'] + sel(q) + rec('way' + q, 560) + ev('way%sa' % q) + rec('own' + q, 330) + ev('way%sb' % q)       # the film, then the game's own sounds
    P['rope'] = ['frames 1850'] + ev('ra') + ['frames 60'] + ev('rb') + ['frames 1200'] + ev('rc') + ['frames 1500'] + ev('rd')
    P['space'] = ['frames 300'] + sel('3') + tap('SPACE') + ['frames 60'] + ev('sa') + tap('SPACE') + ['frames 60'] + ev('sb')
    P['newkey'] = ['frames 300'] + tap('SPACE') + ['frames 60'] + tap('N') + ['frames 60'] + ev('na')
    return P
def main():
    import shutil
    ok = True
    def go(q):
        nm, s = q; d = T + 'sd_' + nm; os.makedirs(d, exist_ok=True); [os.path.exists(d + '/' + f) and os.remove(d + '/' + f) for f in ('HALCYON.DAT', 'HALCYON.VZ')]; os.link('release/HALCYON.DAT', d + '/HALCYON.DAT'); os.link('release/HALCYON.VZ', d + '/HALCYON.VZ'); r = run(nm, ['sdsave off'] + s); [os.remove(d + '/' + f) for f in os.listdir(d)]; os.rmdir(d); return nm, r
    with ThreadPoolExecutor(6) as ex:
        for nm, r in ex.map(go, parts().items()):
            p = pk(r); hits = re.findall(r'multi-block read: (\d+)', r); print('%-7s fclip/fret/go/show/out %s; card errors %s; %s' % (nm, [(q[2], q[3], q[5], q[6], hex(q[7])) for q in p], hits, 'CRASH' if 'CRASH' in r.upper().replace('CRASH $7800', '') else ''), end=' ')
            if nm[:3] == 'way':
                v = [level(T + a + nm[3] + b) for a in ('way', 'own') for b in ('.wav', '_c.wav')]; want = [nm[3] != '2', nm[3] != '1'] * 2; good = all((x > 20) == w for x, w in zip(v, want)); ok &= good; print('film: speaker %.0f cassette %.0f; game: speaker %.0f cassette %.0f %s' % (*v, 'as it should be' if good else 'WRONG'))
            else: print()
    sys.exit(not ok)
if __name__ == '__main__': main()
