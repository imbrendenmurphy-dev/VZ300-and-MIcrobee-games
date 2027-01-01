"""What comes out of the speaker and out of the cassette socket, for each sound setting: the sound setting's music, then the intro by way of the I key.   py tests/sound.py 0|1|2   (speaker, tape, both)
Wanted: nothing from an output that is not chosen; nothing shrill from one that is (edge: what lies over 4 kHz, A-weighted, dB of the rest).  Pictures to build/t/p_*.png"""
import sys; sys.path[:0] = ['tools', 'tests/play', 'tests']
from pages import *
import wave, numpy as np, theme
def wav(f):
    w = wave.open(f); R = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels())[:, 0].astype(float); return x[R // 2:], R
def run(k, ear):
    e = menu(); tap(e, 'O', 40); tap(e, 'A'); tap(e, 'A'); [tap(e, 'SPACE', 30) for _ in range(k or 3)]; assert v(e, 'outp') == k; r = []
    if ear == 'speaker': shot(e, 'sound%d' % k)
    tap(e, ',', 30); tap(e, 'M', 2); assert v(e, 'outp') == k
    f = 'build/t/s%d_%s' % (k, ear); e.do('listen %s;wav %s_tune.wav;frames 300;wavend;frames 120' % (ear, f)); r.append(f + '_tune.wav'); tap(e, 'P', 60); e.do('screen build/t/p_back%d.png 2' % k)
    print('I:', e.do('wav %s_film.wav;tap I 4;until reel 400;frames 900;wavend' % f)[-1:], flush=True); r.append(f + '_film.wav'); e.do('screen build/t/p_film%d.png 2' % k); e.do('tap SPACE 6;until menu 400;frames 40'); print('back at the map; read errors', v(e, 'errors')); e.p.stdin.close()
    for g in r:
        x, R = wav(g); s = x.std(); print('setting %d, %-8s %s: level %6.0f' % (k, ear, g[-8:-4], s), '' if s < 30 else 'edge %.1f worst %.1f' % ((lambda q: (np.median(q), q.max()))(theme.edge(x, R))), flush=True)
if __name__ == '__main__':
    k = int(sys.argv[1]); run(k, sys.argv[2])
