#!/usr/bin/env python3
"""../showcase/: attract_*.png, game_*.png, two contact sheets and showcase.gif, from the running game in ../../VZonPC/vzemu.exe.

  py tools/showcase.py          fly the stages (about 40 s), then make the pictures and the GIF
  py tools/showcase.py --keep   use the recordings already in build/show

The demo pilot flies, with the shield topped up (godmode) so that it gets through.  The attract pictures come from the recording
tools/attract_video.py makes: run that first.  AFTER CHANGING THE GAME the moments picked below move: look at the results."""
import glob, os, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = 'build/show/'; O = '../showcase/'; os.makedirs(D, exist_ok=True); os.makedirs(O, exist_ok=True)
HEAD = 'sdsave off\nsdspc 64\nsdstrict on\nsd release\nsym build/main.sym\nsdlat 6000 500\nsdspi 13\njoyif split\nvz release/FOX5.VZ\nuntil go_film 3000\npoke scbuf+8 7\nseconds 2\ntap J1FIRE 6\nuntil m_new.key 900\nframes 60\n'


def capture():
    def one(n):
        t = HEAD + ('screen %sselect.png\n' % D if n == 1 else '') + 'tap J1RIGHT 5\nframes 9\n' * (n - 1) + 'tap J1FIRE 5\n' + ('seconds 1\ntap J1FIRE 5\nuntil go_eng 900\n' if n == 1 else '')
        open(D + 'v%d.txt' % n, 'w').write(t + 'until fly 900\npoke pilot 1\npoke godmode 1\nframes 100\nvideo %sv%d.vid\nframes 6900\nvideoend\n' % (D, n))
        return subprocess.run(['../../VZonPC/vzemu.exe', D + 'v%d.txt' % n], capture_output=True, text=True)
    with ThreadPoolExecutor(4) as e:
        for r in e.map(one, range(1, 8)):
            if r.returncode: sys.exit(r.stdout[-600:])


class Rec:
    def __init__(s, fn):
        b = zlib.decompress(open(fn, 'rb').read(), -15); s.w, s.h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little'); p = 10; s.pal = [0] * 768; s.f = []; n = s.w * s.h
        while b[p] != 255:
            if b[p] == 2: s.pal[b[p + 1] * 3:b[p + 1] * 3 + 3] = b[p + 2:p + 5]; p += 5
            elif b[p] == 1: s.f.append(b[p + 1:p + 1 + n]); p += 1 + n
            else: s.f.append(s.f[-1]); p += 1
    def pic(s, k):
        i = Image.frombytes('P', (s.w, s.h), s.f[k]); i.putpalette(s.pal); i = i.convert('RGB'); x, y = (s.w - 256) // 2, (s.h - 192) // 2
        return i.crop((x, y, x + 256, y + 192))


R = {}
def pic(src, k):
    if src == 'select': return Image.open(D + 'select.png').convert('RGB')
    if src not in R: R[src] = Rec('build/video/rec.vid' if src == 'A' else D + 'v%s.vid' % src)
    return R[src].pic(k)


# the field of the recording: A the attract video, 1-7 the stages
STILLS = eval(open('tools/moments.txt').read())['stills']; CLIPS = eval(open('tools/moments.txt').read())['clips']


def stills():
    for f in glob.glob(O + 'attract_*.png') + glob.glob(O + 'game_*.png'): os.remove(f)
    for n, (s, k) in STILLS.items(): im = pic(s, k); im.resize((768, 576), 0).quantize(16).save(O + n + '.png', optimize=True)


def sheet(kind, cols=4):
    fs = sorted(glob.glob('%s%s_[0-9]*.png' % (O, kind))); im = Image.new('RGB', (cols * 260 - 4, -(-len(fs) // cols) * 196 - 4))
    for k, f in enumerate(fs): im.paste(Image.open(f).convert('RGB').resize((256, 192), 0), (k % cols * 260, k // cols * 196))
    im.quantize(16).save('%s%s_sheet.png' % (O, kind), optimize=True)


def gif():
    cols = []; out = []; t = []
    for s, a, b, step in CLIPS:                                             # 50 fields a second; step 4 = 12.5 pictures a second
        for k in range(a, b, step):
            im = pic(s, k)
            for _, c in im.getcolors(256):
                if c not in cols: cols.append(c)
            if out and out[-1].tobytes() == im.tobytes(): t[-1] += step * 2
            else: out.append(im); t.append(step * 2)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768])
    fr = [im.quantize(palette=pal, dither=0).resize((512, 384), 0) for im in out]
    fr[0].save(O + 'showcase.gif', save_all=True, append_images=fr[1:], duration=[d * 10 for d in t], loop=0, optimize=False, disposal=1)
    print('showcase.gif: %d pictures, %.1f s, %d colours, %.2f MB' % (len(fr), sum(t) / 100, len(cols), os.path.getsize(O + 'showcase.gif') / 1e6))


if __name__ == '__main__':
    if '--keep' not in sys.argv: capture()
    stills(); sheet('attract'); sheet('game'); gif()
