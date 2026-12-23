"""Records the teaser in vzemu, then makes concept/FOX5-teaser.mp4, the stage loops (GIF) and the storyboard's stills.   py tools/capture.py"""
import os, sys, struct, subprocess, wave, zlib
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(ROOT); sys.path.insert(0, 'tools')
import film, panels
from r3d import rgb
def load(fn):
    b = zlib.decompress(open(fn, 'rb').read(), -15); w, h = struct.unpack('<hh', b[6:10]); p = 10; pal = np.zeros((256, 3), np.uint8); fr = []; last = None
    while p < len(b) and b[p] != 255:
        if b[p] == 2: pal[b[p + 1]] = list(b[p + 2:p + 5]); p += 5
        elif b[p] == 1: last = np.frombuffer(b, np.uint8, w * h, p + 1).reshape(h, w); fr.append(last); p += 1 + w * h
        else: fr.append(last); p += 1
    return fr, pal
def main():
    os.makedirs('concept/panels', exist_ok=True); os.makedirs('build/t', exist_ok=True)
    open('build/t/rec.txt', 'w').write('sdsave off\nsd release\nsdlat 6000 500\nsdspi 13\ncrash\nvz release/FOX5.VZ\nuntilmem $7D94 1 400\nsnowreset\nvideo build/t/rec.vid\nwav build/t/rec.wav\nframes 4222\nwavend\nvideoend\nsnow\n')
    print(subprocess.run(['../VZonPC/vzemu.exe', 'build/t/rec.txt'], capture_output=True, text=True).stdout.strip().splitlines()[-2:])
    fr, pal = load('build/t/rec.vid'); at = 0; S = {}
    for m, n in film.LIST: S[m] = (at, n); at += n
    P = Image.new('P', (1, 1)); P.putpalette(pal.tobytes())
    def pic(i): f = fr[min(len(fr) - 1, 2 * i + 1)]; h, w = f.shape; return f[(h - 192) // 2:(h + 192) // 2, (w - 256) // 2:(w + 256) // 2]
    print('field size', fr[0].shape, len(fr), 'fields')
    def gif(a):
        m, k0, k1 = a; F = []
        for k in range(k0, k1, 2): i = Image.fromarray(pic(S[m][0] + k)[1::3, ::2].repeat(3, 0).repeat(2, 1), 'P'); i.putpalette(pal[:64].tobytes()); F.append(i)
        F[0].save('concept/loop_%s.gif' % m, save_all=True, append_images=F[1:], duration=80, loop=0, disposal=1); return m, os.path.getsize('concept/loop_%s.gif' % m) // 1024
    with ThreadPoolExecutor(4) as e: print(list(e.map(gif, [('title', 0, 192), ('pilots', 0, 240)] + [('s%d' % i, 54, 144) for i in range(1, 7)] + [('s7', 54, 192), ('escape', 0, 144)])))
    for name, m, k in STILLS: Image.fromarray(pal[pic(S[m][0] + k)]).save('concept/panels/%s.png' % name)
    for n in panels.ALL: a, c = panels.one(n); Image.fromarray(rgb(a, c, 1)).save('concept/panels/%s.png' % n)
    r = wave.open('build/t/rec.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); x -= x.mean(); n = len(fr) * 960
    y = np.interp(np.arange(n) * len(x) / n, np.arange(len(x)), x); y *= 26000 / abs(y).max(); w = wave.open('build/t/rec48.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); w.close()
    Image.new('RGB', (512, 384)).save('build/t/plate.png'); open('build/t/plan.txt', 'w').write('build/t/rec.vid|0|%d|build/t/plate.png|25|50\n' % len(fr))
    print(subprocess.run([r'build\video.exe', 'build/t/plan.txt', 'build/t/rec48.wav', 'concept/FOX5-teaser.mp4'], capture_output=True, text=True).stdout[-300:]); print('mp4 %.1f MB' % (os.path.getsize('concept/FOX5-teaser.mp4') / 1e6))
STILLS = [('dawn', 'prologue', 60), ('shadow', 'prologue', 128), ('five_up', 'title', 48), ('logo', 'title', 180), ('tube', 'tunnel', 34), ('scramble1', 's1', 34), ('scramble2', 's1', 88), ('scramble3', 's1', 122), ('murm1', 's2', 20), ('murm2', 's2', 76), ('murm3', 's2', 108),
          ('shadow1', 's3', 24), ('shadow2', 's3', 76), ('shadow3', 's3', 101), ('cinder1', 's4', 28), ('cinder2', 's4', 70), ('cinder3', 's4', 121), ('ghost1', 's5', 30), ('ghost2', 's5', 70), ('ghost3', 's5', 128), ('rook1', 's6', 36), ('rook2', 's6', 104),
          ('spill1', 's7', 62), ('spill2', 's7', 86), ('spill3', 's7', 140), ('core1', 'core', 30), ('core2', 'core', 62), ('home1', 'escape', 34), ('home2', 'escape', 66), ('home3', 'escape', 118), ('end', 'end', 170)] + [('pilot%d' % i, 'pilots', 48 * i + 30) for i in range(5)]
if __name__ == '__main__': main()
