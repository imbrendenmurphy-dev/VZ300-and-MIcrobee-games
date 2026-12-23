"""py game/tools/video.py   build/t/play.vid + .wav (tests/film.txt) -> concept/spillway.mp4, and a sheet of pictures in a row"""
import os, sys, wave, subprocess
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(ROOT); sys.path.insert(0, 'tools')
from capture import load
fr, pal = load('game/build/t/play.vid'); r = wave.open('game/build/t/play.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); x -= x.mean(); n = len(fr) * 960
y = np.interp(np.arange(n) * len(x) / n, np.arange(len(x)), x); y *= 22000 / abs(y).max(); w = wave.open('game/build/t/play48.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); w.close()
os.makedirs('build/t', exist_ok=True); Image.new('RGB', (512, 384)).save('build/t/plate.png'); open('build/t/plan2.txt', 'w').write('game/build/t/play.vid|0|%d|build/t/plate.png|25|25\n' % len(fr))
print(subprocess.run([r'build\video.exe', 'build/t/plan2.txt', 'game/build/t/play48.wav', 'concept/spillway.mp4'], capture_output=True, text=True).stdout[-200:]); print(len(fr), 'fields, %.1f MB' % (os.path.getsize('concept/spillway.mp4') / 1e6))
a = int(sys.argv[1]) if len(sys.argv) > 1 else 640; S = Image.new('RGB', (6 * 262, 5 * 200))
for i in range(30): S.paste(Image.fromarray(pal[fr[a + i * (int(sys.argv[2]) if len(sys.argv) > 2 else 4)]]).crop(((fr[0].shape[1] - 256) // 2, (fr[0].shape[0] - 192) // 2, (fr[0].shape[1] + 256) // 2, (fr[0].shape[0] + 192) // 2)), (i % 6 * 262, i // 6 * 200))
S.save('game/build/t/row.png')
