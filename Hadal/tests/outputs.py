"""The three sound outputs, for each what the speaker and what the cassette socket plays: on its test screen, at the title after it, and in a game; is it kept over power off;
and the test screens themselves.  py tests/outputs.py [card speed] [vz200]  -> build/outputs.png, build/t/o*.wav"""
import subprocess, os, sys, re, wave, shutil, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import sound as S
CARD = sys.argv[1] if len(sys.argv) > 1 else '13'
def one(a):
    k, ear = a; f = 'build/t/o%d%s' % (k, ear); c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi ' + CARD, *(['machine vz200', 'fieldt 70650'] if 'vz200' in sys.argv else []), 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'frames 330', 'snowreset', 'tap T 4', 'frames 60'] + ['tap A 4', 'frames 60'] * k
    c += ['screen %s_t.png 1' % f, 'listen ' + ear, 'wav %s_t.wav' % f, 'frames 800', 'screen %s_v.png 1' % f, 'frames 320', 'wavend', 'screen %s_u.png 1' % f, 'tap SPACE 4', 'frames 150', 'peek outp 1', 'screen %s_i.png 1' % f, 'wav %s_a.wav' % f, 'frames 250', 'wavend', 'tap SPACE 4', 'frames 100', 'tap SPACE 4', 'frames 120', 'down SPACE', 'wav %s_g.wav' % f, 'frames 250', 'wavend', 'up SPACE', 'peek errors 1', 'snow', 'screen %s_g.png 1' % f]
    open(f + '.txt', 'w').write('\n'.join(c) + '\n'); return subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
def load(f): w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 14000, w.getframerate()
if __name__ == '__main__':
    J = [(k, e) for k in range(3) for e in ('speaker', 'cassette')]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, J))
    ref = {q: load('build/t/o0speaker_%s.wav' % q)[0] for q in 'tag'}; bad = 0
    for (k, e), o in zip(J, R):
        r = []
        for q in 'tag':
            y, fs = load('build/t/o%d%s_%s.wav' % (k, e, q)); want = k == 2 or (k == 1) == (e == 'cassette'); loud = y.std(); ok = (loud > .15) == want and (want or loud < .02); bad += not ok; r.append('%s %.2f%s%s' % (dict(t='test', a='title', g='game')[q], loud, '' if ok else ' WRONG', ' sharp %.1f' % np.median(S.edge(y, fs)) if want and q != 'g' else ''))
        print('%-9s heard at the %-8s: %s | kept %s errors %s %s' % (('speaker', 'cassette', 'both')[k], e, ', '.join(r), re.findall(r'outp \w+: (\w+)', o), re.findall(r'errors \w+: (\w+)', o), ' '.join(l[:70] for l in o.splitlines() if 'snow:' in l or 'rash' in l)))
    ims = [Image.open('build/t/o%d%s_%s.png' % (k, 'speaker', q)).convert('RGB') for q in 'tuvig' for k in range(3)]; w, h = ims[0].size; T = Image.new('RGB', (3 * w, 5 * h)); [T.paste(m, (i % 3 * w, i // 3 * h)) for i, m in enumerate(ims)]; T.save('build/outputs.png')
    print('all well' if not bad else '%d WRONG' % bad)
