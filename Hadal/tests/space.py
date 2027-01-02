"""How much room is there?  For each film: the narrowest and the usual height of the widest gap (rows, of 56; we are 9 high) over the places where one flies, and where the narrowest is"""
import sys, os, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc
sol = np.load('build/world.npz')['sol'][:, :, 8:64:4]; run = np.zeros((len(sol), sol.shape[2]), np.int16); best = run.copy()
for y in range(56): run = np.where(sol[:, y], 0, run + 1); best = np.maximum(best, run)
low = best.min(1)
for (m, c), a in Sc.AT.items():
    if m >= 0 and c != 'x': v = low[a:a + Sc.LEN[m, c]]; print('%d%-2s narrowest %2d at %4d, a tenth of the time under %2d, usual %2d%s' % (m + 1, c, v.min(), v.argmin(), np.percentile(v, 10), np.median(v), '   <--' if np.percentile(v, 10) < 19 and c not in '123' else ''))
