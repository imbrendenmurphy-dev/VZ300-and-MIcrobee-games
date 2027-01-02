"""Records what the emulated speaker plays: the title's tune, then 20 seconds of each mile in flight (firing, enemies about) -> build/HADAL-music.wav"""
import subprocess, os, wave, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def one(m):
    f = 'build/t/tune_%d' % (m + 1); c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000']
    if m < 0: c += ['wav %s.wav' % f, 'frames 1500', 'wavend']
    else: c += ['poke reach 6', 'poke mile0 %d' % m, 'frames 30', 'tap SPACE 4', *(['frames 80', 'tap SPACE 4'] if m == 0 else []), 'frames 40', 'down SPACE', 'poke inv 250', 'frames 200', 'wav %s.wav' % f, *(['poke inv 250', 'frames 200'] * 5), 'wavend']
    open(f + '.txt', 'w').write('\n'.join(c) + '\n'); subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); w = wave.open(f + '.wav'); return np.frombuffer(w.readframes(w.getnframes()), np.int16)[::w.getnchannels()]
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: P = list(ex.map(one, range(-1, 6)))
    out = []
    for p in P: p = p.astype(float); n = 11025; p[:n] *= np.linspace(0, 1, n); p[-n:] *= np.linspace(1, 0, n); out += [p, np.zeros(22050)]
    a = np.concatenate(out); w = wave.open('build/HADAL-music.wav', 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(a.astype(np.int16).tobytes()); w.close(); print('%.0f s, loudest %d' % (len(a) / 44100, abs(a).max()))
