"""py tools/video.py   build/t/reel1-7.vid + .wav (tests/reel.sh) -> ../concept/fox5-play.mp4 and build/t/reel.png, eight moments of each"""
import os, sys, wave, subprocess
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(ROOT); sys.path.insert(0, 'tools')
from capture import load
T = 'fox5/build/t/'; snd = []; plan = ''; S = Image.new('RGB', (8 * 260, 7 * 196))
Image.new('RGB', (512, 384)).save(T + 'plate.png')
for s in range(1, 8):
    fr, pal = load(T + 'reel%d.vid' % s); r = wave.open(T + 'reel%d.wav' % s); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); x -= x.mean(); n = len(fr) * 960
    y = np.interp(np.arange(n) * len(x) / n, np.arange(len(x)), x); f = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / 2400); snd.append(y * f)
    plan += T + 'reel%d.vid|0|%d|%splate.png|25|25\n' % (s, len(fr), T); h, w = fr[0].shape
    for i in range(8): S.paste(Image.fromarray(pal[fr[i * (len(fr) - 1) // 7]]).crop(((w - 256) // 2, (h - 192) // 2, (w + 256) // 2, (h + 192) // 2)), (i * 260, (s - 1) * 196))
y = np.concatenate(snd); y *= 22000 / abs(y).max(); w = wave.open(T + 'reel48.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); w.close()
open(T + 'reelplan.txt', 'w').write(plan); S.save(T + 'reel.png'); out = 'concept/fox5-play.mp4'
print(subprocess.run([r'build\video.exe', T + 'reelplan.txt', T + 'reel48.wav', out], capture_output=True, text=True).stdout[-200:], len(y) / 48000, 's, %.1f MB' % (os.path.getsize(out) / 1e6))
