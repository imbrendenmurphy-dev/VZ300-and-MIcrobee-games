"""The teaser's cutting list.   py tools/film.py        contact sheet of everything in build/sheet.png
                               py tools/film.py NAME   one shot in build/shot_NAME.png"""
import os, sys, pickle, hashlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots
from r3d import rgb
LIST = [('prologue', 144), ('title', 192), ('pilots', 240), ('tunnel', 48), ('s1', 144), ('s2', 144), ('s3', 144), ('s4', 144), ('s5', 144), ('s6', 144), ('s7', 192), ('core', 96), ('escape', 144), ('end', 192)]     # a bar of the music is 48 pictures
def end(k, n): return shots.title(k + 1000 * 0, n, True, False)
def one(a):
    name, k, n = a; p = (end if name == 'end' else getattr(shots, name))(k, n); return p.a.astype(np.uint8), p.css
def sig(): return hashlib.md5(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb').read() for f in ('shots.py', 'hud.py', 'models.py', 'r3d.py'))).hexdigest()
def render(names=None, step=1):
    todo = [(m, k, n) for m, n in LIST if not names or m in names for k in range(0, n, step)]
    with ProcessPoolExecutor() as e: r = list(e.map(one, todo, chunksize=6))
    out = {}
    for (m, k, n), v in zip(todo, r): out.setdefault(m, []).append(v)
    return out
def full():
    f = 'build/film_%s.pkl' % sig()
    if not os.path.exists(f): pickle.dump(render(), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
def sheet(v, fn, cols=5, s=1):
    c = [np.pad(rgb(a, css, s), ((2, 2), (2, 2), (0, 0))) for a, css in v]
    while len(c) % cols: c.append(np.zeros_like(c[0]))
    Image.fromarray(np.vstack([np.hstack(c[i:i + cols]) for i in range(0, len(c), cols)])).save(fn)
if __name__ == '__main__':
    os.makedirs('build', exist_ok=True)
    if len(sys.argv) > 1:
        for m in sys.argv[1:]: n = dict(LIST)[m]; sheet(render([m], max(1, n // 20))[m][:20], 'build/shot_%s.png' % m)
    else:
        v = []
        for m, n in LIST: q = render([m], n // 5)[m][:5]; v += q
        sheet(v, 'build/sheet.png')
