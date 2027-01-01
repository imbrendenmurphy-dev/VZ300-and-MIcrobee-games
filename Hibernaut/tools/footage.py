"""Real play for the film that explains the game: the test bot plays, the emulator films.   py tools/footage.py [name ...]  -> build/foot/NAME.npz (every field: 64 x 128 colours, css), build/foot.png"""
import sys, os, subprocess
sys.path[:0] = ['tests', 'tools']
B = lambda *a: sum(1 << i for i in a)
def film(name):
    from ride import VZ, REG, Lost, U, D, L, R_, F, J; import world as W
    z = VZ((), 'foot_' + name); z.alone = False; raw = 'build/foot/%s.raw' % name; shoot = [0]; pic = z.pic
    def p2(h): shoot[0] += 1; return pic(h | F if gun and shoot[0] % 6 < 3 else h)
    gun = 0
    def go(pos, warm=0, pw=0, **k): z.begin(pos, warm, pw, life=9, **k); z.poke(shown_g=255); z.on(); z('video ' + os.path.abspath(raw))
    if name == 'run': go((W.ORCHARD, 14, 32), 2, 1); gun = 1; z.pic = p2; z.to(84 * 4, 91 * 4, 53 * 4, 54 * 4 + 1, 9)
    if name == 'cold': go((W.STACKS, 24, 19), 0, 1); gun = 1; z.pic = p2; z.to(80 * 4, 84 * 4, 21 * 4, 22 * 4 + 1, 9)
    if name == 'curl':
        go((W.STACKS, 162, 86) if 0 else (W.STACKS, 184, 86), 0, 1); z.wall(W.STACKS, 0); [z.on(L if _ < 60 else L | F) for _ in range(75)]
    if name == 'hearth': go((W.STACKS, 212, 86), 0, 1); z.hearth(W.STACKS); [z.on() for _ in range(60)]
    if name == "cradle": go((W.STACKS, 206, 86), 1, 1); z.to(183 * 4, 185 * 4 + 1, 85 * 4, 86 * 4 + 1, 9); [z.on() for _ in range(50)]
    if name == 'picks': go((W.STACKS, 160, 32), 0, B(0, 1, 2, 3)); z.to(166 * 4, 171 * 4, 12 * 4, 16 * 4, 16)
    if name == 'swim': go((W.WELL, 96, 44), 4, B(0, 1, 2, 3, 4)); z.to(98 * 4, 112 * 4, 62 * 4, 72 * 4, 16); z.to(138 * 4, 146 * 4, 52 * 4, 64 * 4, 16)
    if name == 'line': go((W.FOUNDRY, 96, 30), 0, B(0, 1, 2, 3, 4, 5)); [z.on(k) for k, n in ((U, 12), (U | F, 2), (0, 15), (R_, 2), (0, 4), (F, 2), (0, 16), (R_, 2), (0, 4), (F, 2), (0, 16), (R_, 2), (0, 4), (F, 2), (0, 16)) for _ in range(n)]
    print(name, z('videoend'), z.pics); [q.kill() for q in (z.p, z.pilot.p)]; pack(name)
def fight(name):
    import fights, ride; raw = 'build/foot/%s.raw' % name; n = dict(mother=0, gardener=1, shoal=2, smelt=3, cantor=4)[name]
    class Z(ride.VZ):
        t = 0
        def press(z, h):
            z.t += 1
            if z.t == 14: z.n0 = 1; z.many(['video ' + os.path.abspath(raw)])
            if z.t == 330: z.many(['videoend']); [q.kill() or q.wait() for q in (z.p, z.pilot.p)]; raise ride.Lost('filmed')
            return super().press(h)
    fights.VZ = Z
    try: fights.fight(n, 'gun', [])
    except BaseException as e: print(type(e).__name__, e)
    pack(name)
def pack(name):
    import numpy as np, zlib; raw = 'build/foot/%s.raw' % name; b = zlib.decompress(open(raw, 'rb').read(), -15); os.remove(raw); w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little'); p = 10; pal = {}; out = []
    while b[p] != 255:
        if b[p] == 2: pal[b[p + 1]] = tuple(b[p + 2:p + 5]); p += 5
        elif b[p] == 1: out.append(np.frombuffer(b, np.uint8, w * h, p + 1).reshape(h, w)[1::h // 64, 1::w // 128]); p += 1 + w * h
        else: out.append(out[-1]); p += 1
    P = np.array([(48, 210, 0), (193, 229, 0), (76, 58, 180), (154, 50, 54), (191, 200, 173), (65, 175, 113), (200, 78, 240), (212, 127, 0)]); m = np.zeros(256, np.uint8)
    for n, c in pal.items(): d = ((P - c) ** 2).sum(1); m[n] = d.argmin(); d.min() > 300 and print('   colour', n, c, d.min())
    v = m[np.array(out)]; print(name, v.shape); np.savez_compressed('build/foot/%s.npz' % name, v=v & 3, css=(np.median(v >> 2, 2)).astype(np.uint8))
FIGHTS = ['mother', 'gardener', 'shoal', 'smelt', 'cantor']; ALL = ['run', 'cold', 'curl', 'hearth', 'picks', "swim", "line", "cradle"] + FIGHTS
def sheet(names, n=8):
    import numpy as np; from PIL import Image; sys.path.insert(0, 'build'); from look import rgb; rows = []
    for a in names:
        if os.path.exists('build/foot/%s.npz' % a): z = np.load('build/foot/%s.npz' % a); v, c = z['v'], z['css']; rows.append(np.hstack([np.pad(rgb(v[i], c[i]), ((1, 1), (1, 1), (0, 0))) for i in np.linspace(0, len(v) - 1, n).astype(int)]))
    a = np.vstack(rows); Image.fromarray(a).resize((a.shape[1] * 3 // 2, a.shape[0] * 9 // 4), 0).save('build/foot.png')
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '-': (fight if sys.argv[2] in FIGHTS else film)(sys.argv[2]); sys.exit()
    names = sys.argv[1:] or ALL; from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex:
        for o in ex.map(lambda n: subprocess.run([sys.executable, 'tools/footage.py', '-', n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout, names): print(o[-700:])
    sheet(names)
