"""The compiled renderer (Rast.cs) behind r3d's interface, for filming whole stages.

  j = Job(); p = j.picture(cam, dots, rows)          dots: the 64 x 128 picture to draw over
  p.draw(mesh, pos, R, scale, sun, amb, fog, flat, swap, sprite=False)
  for dots, sprites in j.run(): ...                  sprites: (x, y, array of dots, 255 = clear) or None, in the order drawn"""
import os, struct, subprocess, tempfile
import numpy as np
from r3d import IDX, SUN
HERE = os.path.dirname(os.path.abspath(__file__)); EXE = os.path.join(os.path.dirname(HERE), 'build', 'rast.exe'); EYE = np.eye(3)


def exe():
    src = os.path.join(HERE, 'Rast.cs')
    if not os.path.exists(EXE) or os.path.getmtime(EXE) < os.path.getmtime(src):
        subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-platform:x64', '-out:' + EXE, src])
    return EXE
def pack_mesh(m, swap):
    o = [struct.pack('<i', len(m.f))]
    for idx, mat, lift, two in m.f:
        mat = (swap or {}).get(mat, mat); assert len(idx) <= 12 and len(mat) <= 8; o.append(struct.pack('<BBBBf', len(idx), len(mat), bool(two), 0, lift) + bytes(IDX[c] for c in mat).ljust(8, b'\0') + np.asarray([m.V[i] for i in idx], '<f4').tobytes())
    return b''.join(o)


class Pictured:
    def __init__(p, job, cam, dots, rows): p.job = job; p.h = np.asarray(dots, np.uint8).tobytes() + struct.pack('<i', rows) + np.concatenate([cam.p, cam.R.ravel(), [cam.f, cam.cx, cam.cy]]).astype('<f8').tobytes(); p.d = []; p.n = 0
    def draw(p, mesh, pos=(0, 0, 0), R=None, scale=1.0, sun=SUN, amb=.18, fog=None, flat=0, swap=None, sprite=False):
        k = id(mesh), id(swap); M = p.job.m
        if k not in M: M[k] = len(M); p.job.mb.append(pack_mesh(mesh, swap)); p.job.keep.append((mesh, swap))
        p.d.append(struct.pack('<ii', M[k], sprite) + np.concatenate([pos, (EYE if R is None else R).ravel(), sun, [scale, amb], fog or (0, 0), [flat]]).astype('<f8').tobytes()); p.n += sprite
class Job:
    def __init__(j): j.m = {}; j.mb = []; j.keep = []; j.p = []
    def picture(j, cam, dots, rows): j.p.append(Pictured(j, cam, dots, rows)); return j.p[-1]
    def run(j):
        with tempfile.TemporaryDirectory() as t:
            a, b = os.path.join(t, 'job'), os.path.join(t, 'out')
            with open(a, 'wb') as f:
                f.write(struct.pack('<i', len(j.mb)) + b''.join(j.mb) + struct.pack('<i', len(j.p)))
                for p in j.p: f.write(p.h + struct.pack('<i', len(p.d)) + b''.join(p.d))
            subprocess.check_call([exe(), a, b]); o = np.fromfile(b, np.uint8)
        at = 0
        for p in j.p:
            dots = o[at:at + 8192].reshape(64, 128).copy(); at += 8192; S = []
            for _ in range(p.n):
                x, y, w, h = map(int, o[at:at + 4]); at += 4
                if w: S.append((x, y, o[at:at + w * h].reshape(h, w))); at += w * h
                else: S.append(None)
            yield dots, S
        assert at == len(o)
