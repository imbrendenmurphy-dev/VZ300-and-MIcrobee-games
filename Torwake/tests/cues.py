"""Every guardian but the finger: what is seen and heard when a blow counts, and when it is refused?   py tests/cues.py   picture: build/t/cues.png (a row a case)"""
import sys, re, numpy as np; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
exec(open('tests/hand.py', encoding='utf8').read().split('def plate')[0])
CASE = [(1, 'hit', dict(bst=2, bct=60)), (1, 'no', dict(bst=0, bct=60)), (2, 'hit', dict(breath=90, wind=0, bst=1)), (2, 'no', dict(breath=20, wind=1, bst=0)), (3, 'hit', dict(bst=2, beat=15)), (3, 'no', dict(bst=0, beat=15)), (5, 'hit', dict(dphase=1)), (5, 'no', dict(dphase=0))]
def one(c):
    n, k, st = c; d = U.D[n - 1]; b = d['boss']; nm = d['name'].lower(); ox = (n - 1) % 2 * 1024; x = ox + (b[0] + b[2]) * 8; f = 'cue_%d_%s' % (n, k); out = []
    for hit in (1, 0):                                                                   # (the same again without the blow, to compare)
        P = ['until play.frame 20', 'poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy 60', 'poke hy+1 0', 'poke hinv 60', 'poke hknock 0', 'poke hdir 3', 'poke bossx %d' % (x + 16 & 255), 'poke bossx+1 %d' % (x + 16 >> 8), 'poke bossy 60', 'poke bossy+1 0', 'poke noise 0'][:12] + ['poke %s %d' % v for v in st.items()]
        h = [c.replace('ov_hand', 'ov_' + nm).replace('poke goto 4', 'poke goto %d' % n) for c in HEAD]
        c2 = h + ['until play.frame 20', 'poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy 60', 'poke hy+1 0', 'poke hinv 60', 'frames 60'] + P + ['frames 3'] + P + ['peek bhp', 'wav build/t/%s%d.wav' % (f, hit)] + (['down SPACE'] if hit else [])
        for i in range(10): c2 += ['frames 3', 'screen build/t/%s%d_%d.png 3' % (f, hit, i), 'peek sparkt', 'peek bfl'] + (['up SPACE'] if i == 1 else [])
        t = 'build/t/%s%d.txt' % (f, hit); open(t, 'w').write('\n'.join(c2 + ['wavend', 'peek bhp', 'peek hlife']) + '\n'); out.append(subprocess.run(['../VZonPC/vzemu.exe', t], stdout=-1, stderr=-2, text=True, timeout=80).stdout)
    v = lambda s: [int(q, 16) for q in re.findall(r'^%s \w+: (\w\w)' % s, out[0], re.M)]
    return '%-6s %-4s' % (nm, k), 'life', v('bhp'), 'spark', v('sparkt'), 'flicker', v('bfl'), 'crash' if 'CRASH' in out[0] else ''
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as e: [print(*r) for r in e.map(one, CASE)]
    a = Image.new('RGB', (8 * 262, 8 * 198))
    for r, (n, k, _) in enumerate(CASE):
        for i in range(8): a.paste(Image.open('build/t/cue_%d_%s1_%d.png' % (n, k, i + 1)).convert('RGB').resize((258, 194)), (i * 262, r * 198))
    a.save('build/t/cues.png')
