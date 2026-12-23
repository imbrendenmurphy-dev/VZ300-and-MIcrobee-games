"""Is the flight smooth?   py tools/joins.py
At every join between two segments: how far the camera jumps (degrees of yaw, pitch, roll; height).  A segment that may end as
soon as its job is done (flag 1), or that is flown again, is tried at every moment the engine can leave it: every JOIN pictures.
Inside each segment: the sharpest change of turning rate, degrees a picture per picture."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, stagelib as L
JOIN = getattr(L, 'JOIN', 1)
def pose(s, k):
    c = s.frame.cam(k, s.nv // 2); f = c.R[:, 2]; u = c.R[:, 1]; y = math.degrees(math.atan2(f[0], f[2])); p = math.degrees(math.asin(max(-1, min(1, f[1]))))
    r = np.array((math.cos(math.radians(y)), 0, -math.sin(math.radians(y)))); return np.array((y, p, math.degrees(math.atan2(u @ r, u @ np.cross(f, r))), c.p[1]))
def main():
    worst = 0
    for m in sys.argv[1:] or L.STAGES:
        S = {s.name: s for s in L.stage(m).SEGS}
        for s in S.values():
            P = np.array([pose(s, k) for k in range(s.n)]); a = np.abs(np.diff(P[:, :3], 2, axis=0)).max(1); print('%s %-8s n %4d flags %2d  sharpest %.2f at %d   turns at most %.2f' % (m, s.name, s.n, s.flags, a.max(), a.argmax(), np.abs(np.diff(P[:, :3], axis=0)).max()))
            for to in {s.next, s.alt} - {None}:
                early = [k for k in range(30, s.n) if k % JOIN == 0] if s.flags & 1 and to == s.next else []; q = pose(S[to], 0); D = [np.abs(pose(s, k) - q) for k in early + [s.n]]; d = np.max(D, 0); worst = max(worst, d[:3].max())
                print('       -> %-8s jump: yaw %5.1f  pitch %5.1f  roll %5.1f  height %5.1f' % (to, *d))
    print('worst jump %.1f degrees' % worst)
if __name__ == '__main__': main()
