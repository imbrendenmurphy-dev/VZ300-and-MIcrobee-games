"""The title's whole round (intro, title, stories, how to play, pieces of the game, the log) as sheets, a picture every STEP fields, made in parts side by side;
and what was left out, snow, bad bytes.  py tests/attract.py [STEP]  -> build/attract_1.png ..."""
import subprocess, os, sys, re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import cine
st = int(sys.argv[1]) if len(sys.argv) > 1 else 100; L = dict(cine.CLIPS); n = (2 * sum(L[s[0]] for s in cine.SHOWS) + 700) // st; K = 5; os.makedirs('build/t/at', exist_ok=True)
def one(k):
    a, b = n * k // K, n * (k + 1) // K; c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'snowreset', 'frames %d' % (a * st + 1)]
    for i in range(a, b): c += ['frames %d' % st, 'screen build/t/at/%d.png 1' % i]
    f = 'build/t/attract%d.txt' % k; open(f, 'w').write('\n'.join(c + ['peek rlate 1', 'peek errors 1', 'snow', 'sdhits']) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    return 'to %d s: left out %s, errors %s; %s' % (b * st // 50, *[re.findall(r'(?m)^%s \w+: (.*)' % q, o) for q in ('rlate', 'errors')], ' | '.join(l[:150] for l in o.splitlines() if 'snow:' in l or 'other than' in l or 'rash' in l))
with ThreadPoolExecutor(K) as ex: print('\n'.join(ex.map(one, range(K))))
a = Image.open('build/t/at/0.png'); w, h = 256, a.height * 256 // a.width; per = 56
for s in range((n + per - 1) // per):
    m = min(per, n - s * per); S = Image.new('RGB', (7 * (w + 3), (m + 6) // 7 * (h + 3)))
    for i in range(m): S.paste(Image.open('build/t/at/%d.png' % (s * per + i)).convert('RGB').resize((w, h)), (i % 7 * (w + 3), i // 7 * (h + 3)))
    S.save('build/attract_%d.png' % (s + 1)); print(S.size, m)
