"""What a hit on a guardian looks like: a shot is laid on the sore spot of each, and again five pictures later; ten pictures of each in build/glow.png.  Checked: the glow is exactly the body stored with the picture, it starts at once, and never more than three times a second.   py tests/glow.py [N]"""
import sys, os, subprocess; sys.path.insert(0, 'tests'); from ride import *
import numpy as np
from PIL import Image
WHERE = [0, 1, 2, 3, 4, 6]
def body(r):
    m = np.zeros(1792, bool); at = 0
    for i in range(0, 214, 2):
        at += int(r[i])
        if r[i + 1] == 255: return m.reshape(56, 32)
        n = (160 - int(r[i + 1])) // 5; m[at:at + n] = True; at += n
def one(n):
    r = WHERE[n]; q = REG[r].boss; z = VZ([], 'g%d' % n); z.begin((r, (q[1] + q[3]) // 2, q[4]), 0 if n == 5 else 1 << r, 1023 if n else 1, (), (), (), 6 + n)
    for _ in range(20):
        if z.peek('ovl')[0] == 1: break
        z.hold(0); z('frames 5')
    z.hold(0); z.many(['poke met 1', 'sym build/ov_fight.sym', 'until picture 200']); k = 0
    while z.peek('now')[0] != 1 and k < 400: z('frames 0'); z('until picture 20'); k += 1
    hp = z.peek('hp')[0]; pics = []; starts = []; bad = 0; last = 0; HIT = SYM['shots']
    for _ in range(120):
        z('until weak 20')
        if z.peek('$6704')[0]: break
        z('until picture 20')
    for t in range(60):
        if t % 5 == 0:
            z('until weak 20'); w = z.peek('$6701', 4)
            if w[2] or w[3]:
                for a, b in enumerate((8, (w[0] + w[2]) // 2, 0, (w[1] + w[3]) // 2, 0, 0, 0)): z('poke $%04X %d' % (HIT + a, b))
        z('until glow 20'); before = np.array([int(v, 16) for v in z('peek $6000 2048').split(':', 1)[1].replace(':', ' ').split() if len(v) == 2], np.uint8); z('until lines_of 20'); after = np.array([int(v, 16) for v in z('peek $6000 2048').split(':', 1)[1].replace(':', ' ').split() if len(v) == 2], np.uint8); g = z.peek('glowt')[0]
        if g > last: starts.append(t)
        last = g; m = body(before[1834:]); a = before[:1792].reshape(56, 32); want = np.where(m, (a | 0x55) ^ (0 if g >= 8 else 0xAA), a) if g >= 6 else a
        bad += int((after[:1792].reshape(56, 32) != want).sum())
        z('until picture 20'); z('frames 1')
        if t < 10: z.shot('%d' % t); pics.append(z.shots[-1])
    f = {0: [], 1: []}; at = None                                                             # fields a picture takes with the glow and without
    for t in range(80):
        z('until weak 20'); w = z.peek('$6701', 4)
        if t % 5 == 0 and w[3]: z.many(['poke $%04X %d' % (HIT + a, b) for a, b in enumerate((8, (w[0] + w[2]) // 2, 0, (w[1] + w[3]) // 2, 0, 0, 0))])
        z('until lines_of 20'); g = z.peek('glowt')[0] >= 6; now = int(z('until picture 20').split()[-1])
        if at: f[g].append(now - at)
        at = now
    print('   fields a picture: glowing', {k: f[1].count(k) for k in sorted(set(f[1]))}, 'else', {k: f[0].count(k) for k in sorted(set(f[0]))})
    if starts != [] and min(np.diff(starts), default=99) < 9: bad += 1000
    print('%d  hp %d -> %d, glows at pictures %s, wrong bytes %d | %s' % (n, hp, z.peek('hp')[0], starts, bad, ' '.join(z.end().split('\n')[:1])[:200])); return pics
if __name__ == '__main__':
    if len(sys.argv) > 1: one(int(sys.argv[1])); sys.exit()
    P = [subprocess.Popen([sys.executable, 'tests/glow.py', str(n)], stdout=-1, stderr=-2, text=True) for n in range(6)]; [print(p.communicate()[0][-900:]) for p in P]
    s = [[Image.open('build/t/g%d_%d.png' % (n, t)) for t in range(10)] for n in range(6)]; w, h = s[0][0].size; w //= 2; h //= 2; o = Image.new('RGB', (w * 10, h * 6))
    for n in range(6):
        for t in range(10): o.paste(s[n][t].convert('RGB').resize((w, h), 0), (t * w, n * h))
    o.save('build/glow.png')
