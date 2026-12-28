"""Merrin's walk and the blows, picture by picture: build/t/moves_*.png.   py tests/moves.py"""
import sys, math; sys.path.insert(0, 'tools'); sys.path.insert(0, 'tests')
import voyage as V, soak
from PIL import Image
def strip(r, name, n, w=8, crop=(64, 44)):
    im = []
    for i in range(n):
        r.do('screen build/t/mv.png 1'); x, y = r.g('hx', 2); cx, cy = r.g('camx', 2); q = Image.open('build/t/mv.png').convert('RGB'); k = q.width / 128 if q.width < 300 else None; im.append((q, x - cx, y - cy)); r.run(2)
    W, H = im[0][0].size; sx, sy = SC(W, H); o = Image.new('RGB', (w * crop[0] * 4, -(-n // w) * crop[1] * 6))
    for i, (q, x, y) in enumerate(im):
        b = q.crop((OX + (x - crop[0] // 2) * sx, OY + (y - 28) * sy, OX + (x + crop[0] // 2) * sx, OY + (y - 28 + crop[1]) * sy)).resize((crop[0] * 4 - 4, crop[1] * 6 - 4), 0); o.paste(b, (i % w * crop[0] * 4, i // w * crop[1] * 6))
    o.save('build/t/moves_%s.png' % name)
OX = OY = 0
def SC(W, H):
    global OX, OY
    sx = 2 if W >= 256 else 1; OX, OY = (W - 128 * sx) // 2, (H - 64 * sx * 1.5) // 2; return sx, sx * 1.5
if __name__ == '__main__':
    r = soak.start(); r.do('poke $%X 3' % (V.S + 11)); r.go((100, 126), 3); r.do('screen build/t/mv.png 1'); print(Image.open('build/t/mv.png').size)
    for k in ('DOWN', 'UP', 'LEFT', 'RIGHT'): r.hold([k]); strip(r, 'walk_' + k, 8); r.hold(()); r.run(4)
    for k in ('DOWN', 'UP', 'LEFT', 'RIGHT'):
        r.hold([k]); r.run(3); r.hold(()); r.run(6); r.hold(['FIRE']); r.run(6); r.hold(()); r.run(2); r.hold(['FIRE']); strip(r, 'blow_' + k, 16); r.hold(()); r.run(30)
    r.hold(['FIRE']); r.run(60); strip(r, 'ready', 4); r.hold(()); strip(r, 'round', 16); r.p.kill()
