"""The finger in the Hand's last room: from every side of all that is seen of it, and at every moment while it is down, does a blow count?   py tests/finger.py   (o: it counts, .: it does not)"""
import re, sys, subprocess; from concurrent.futures import ThreadPoolExecutor
src = open('tests/hand.py', encoding='utf8').read().split('def plate')[0]; exec(src); b = d['boss']; LAND = int(re.search(r'^LANDED\s+equ\s+(\d+)', open('src/ov_hand.asm').read(), re.M)[1])
IN = put((b[0] + b[2]) * 8 + 40, 64) + ['frames 6', 'untilmem ft %d 900' % (LAND - 1), 'peek fx 4', 'peek bhp']
def blow(j):
    dx, dy, f, wait, pic = j; n = 'fg_%d_%d_%d_%d' % (dx, dy, f, wait); x, y = 1024 + (b[0] + b[2]) * 8 + 40 + dx, 64 + dy
    c = IN + ['poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % y, 'poke hdir %d' % f, 'poke hknock 0', 'poke hinv 40'] + ['frames %d' % wait] * (wait > 0) + ['down SPACE', 'frames 5', 'up SPACE']
    c += ['frames 1' if 0 else 'frames 2', *sum((['frames 3', 'screen build/t/%s_%d.png 3' % (n, i)] for i in range(8)), [])] if pic else ['frames 24']
    r = run(n, c + ['peek bhp']); v = re.findall(r'^bhp \w+: (\w\w)', r, re.M); return j, int(v[-1], 16) < int(v[0], 16), 'NOT' not in r
if __name__ == '__main__':
    G = [(dx, dy, 3 if dx < 0 else 2, 8, 0) for dx in (-22, -16, 16, 22) for dy in (-26, -18, -10, 0, 8)] + [(dx, dy, 1 if dy > 0 else 0, 8, 0) for dx in (-6, 6) for dy in (-18, 12, 20)]; T = [(-16, 0, 3, w, 0) for w in range(0, 80, 6)]
    with ThreadPoolExecutor(5) as e: o = list(e.map(blow, G + T))
    R = {j[:4]: ok for j, ok, good in o if good}; print('late:', [j for j, _, good in o if not good])
    for dy in (-26, -18, -10, 0, 8): print('%4d rows from its tip:' % dy, ' '.join('%d:%s' % (dx, 'o' if R.get((dx, dy, 3 if dx < 0 else 2, 8)) else '.') for dx in (-22, -16, 16, 22)))
    print('from above and below:', {k[:2]: v for k, v in R.items() if k[2] < 2}); print('fields after it lands:', ' '.join('%d:%s' % (w, 'o' if R.get((-16, 0, 3, w)) else '.') for w in range(0, 80, 6)))
    blow((-16, 0, 3, 8, 1)); from PIL import Image; q = [Image.open('build/t/fg_-16_0_3_8_%d.png' % i).convert('RGB').resize((388, 292)) for i in range(8)]; a = Image.new('RGB', (4 * 392, 2 * 296)); [a.paste(p, (i % 4 * 392, i // 4 * 296)) for i, p in enumerate(q)]; a.save('build/t/finger.png')
