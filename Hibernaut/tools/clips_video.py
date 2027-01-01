"""Short videos: video/HIBERNAUT-intro.mp4 (from attract_video.py's recording) and video/HIBERNAUT-new-in-1.11.mp4 (12 swims, is hurt, lands, warms the hands).   py tools/clips_video.py intro | new"""
import os, sys, subprocess, wave, zlib; import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tests', 'tools']; W = sys.argv[1]; D = 'build/video_%s/' % W; os.makedirs(D, exist_ok=True); V = D + 'rec.vid'; A = D + 'rec.wav'; most = 10 ** 9
if W == 'intro': V, A, most = 'build/video/rec.vid', 'build/video/rec.wav', 61 * 50; OUT = 'video/HIBERNAUT-intro.mp4'
else:
    OUT = 'video/HIBERNAUT-new-in-1.11.mp4'; from ride import *; D = 'build/video_%s/' % W; boss = tuple(r for r in range(8) if REG[r].boss); x, y = REG[0].hearth; z = None
    clear = lambda: z.many(['poke ents+%d 0' % (i * 10) for i in range(24)])
    def go(*a): [(clear(), z.on(k)) for k, n in a for _ in range(n)]
    def at(pos, warm): z.poke(shown_g=255, warms=warm, restr=pos[0], restx=pos[1] * 4, resty=pos[2] * 4, hlife=6, goto=2); z.on(); z.poke(hidle=0); go((0, 8))
    z = VZ([], 'clip'); z.begin((2, 212, 86), 255, 1023, (), boss); z.poke(shown_g=255); go((0, 6)); z.many(['wav ' + A, 'video ' + V + ' border'])
    go((0, 10), (R_, 22), (R_ | J, 2), (R_, 20), (L, 24), (L | J, 2), (L, 24), (0, 10))                            # swimming
    at((0, 150, 86), 0); go((L, 6), (0, 4)); [(z.poke(hinv=30, hknock=3, hvx=v, hvy=0xFD00, hmode=1, flash=3), go((0, 40))) for v in (4, 4)]; go((R_, 6), (0, 4)); z.poke(hinv=30, hknock=3, hvx=252, hvy=0xFD00, hmode=1, flash=3); go((0, 40))      # hurt
    at((0, 46, 22), 0); z.poke(hx=184, hy=88); go((0, 10)); [(z.poke(hx=184, hy=34, hvy=0, hmode=1, hface=f), go((0, 36))) for f in (0, 1, 0)]; go((R_ | J, 16), (R_, 10))    # down from high up
    at((0, x - 14, y), 1); go((0, 6), (R_, 8), (0, 110), (R_, 14), (L, 2), (0, 90)); z.many(['videoend', 'wavend']); z.p.stdin.close(); z.p.wait(20); z.pilot.p.kill()      # at the hearth
b = zlib.decompress(open(V, 'rb').read(), -15); p, n = 10, 0; w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little')
while b[p] != 255: k = b[p]; p += {0: 1, 1: 1 + w * h, 2: 5}[k]; n += k != 2
r = wave.open(A); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float).reshape(-1, r.getnchannels())[:, 0]; m = n * 960; y = np.interp(np.arange(m) * len(x) / m, np.arange(len(x)), x); n = min(n, most); y = y[:n * 960]; y -= y.mean(); y *= 26000 / abs(y).max()
o = wave.open(D + 'rec48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); o.close()
from PIL import Image
Image.new('RGB', (w * 4, h * 4)).save(D + 'plate.png'); open(D + 'plan.txt', 'w').write('%s|0|%d|%splate.png|0|0\n' % (V, n, D)); open(D + 'video.cs', 'w').write(open('tools/video.cs').read().replace('2200000', '2600000'))
subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:' + D.replace('/', '\\') + 'video.exe', '-r:System.Drawing.dll', D.replace('/', '\\') + 'video.cs'], check=True); subprocess.run([os.path.abspath(D + 'video.exe'), D + 'plan.txt', D + 'rec48.wav', OUT], check=True); print(OUT, n / 50, 's, %.1f MB' % (os.path.getsize(OUT) / 1e6))
if W == 'new':                                                                            # a look at it
    f = []; p = 10; pal = {}; a = None
    while b[p] != 255:
        if b[p] == 2: pal[b[p + 1]] = tuple(b[p + 2:p + 5]); p += 5
        elif b[p] == 1: a = b[p + 1:p + 1 + w * h]; f.append(a); p += 1 + w * h
        else: f.append(a); p += 1
    P = np.zeros((256, 3), np.uint8); [P.__setitem__(k, v) for k, v in pal.items()]; g = [P[np.frombuffer(f[len(f) * i // 24 + 20], np.uint8).reshape(h, w)] for i in range(24)]; g = np.vstack([np.hstack(g[i:i + 6]) for i in range(0, 24, 6)]); Image.fromarray(g).resize((1800, 1800 * g.shape[0] // g.shape[1]), 0).save('build/video_new.png')
