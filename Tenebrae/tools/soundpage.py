"""The three pages on which one chooses where the sound goes, and tries it (src/ov_sound.asm).   py tools/soundpage.py -> build/soundpage.png"""
import numpy as np, os, sys
from reels import Pic, write, seg, rect, ell, grow, X, Y, H, W, MD, LT, DK, HOT, CH, QT
NAMES = ['INTERNAL SPEAKER', 'CASSETTE OUT', 'SPEAKER AND CASSETTE']
ABOUT = [['THE ONE IN THE VZ.', 'NOTHING TO PLUG IN.'], ['TAPE SOCKET TO AN', 'AMP. THE VZ IS MUTE.'], ['THE VZ ITSELF, AND', 'THE TAPE SOCKET.']]
TESTS = ['ONE LONG TONE', 'EIGHT NOTES UPWARDS', 'NOISES OF THE GAME', 'COUNT THE PLAYER\'S VOICES']
ROW0 = 32                                                                                   # the first test's row; six rows each (ov_sound.asm)
def cone(v, x, y, r=9):
    v[ell(x, y, r, r / 1.45)] = LT; v[ell(x, y, r - 1.8, r / 1.45 - 1.3)] = MD; v[ell(x, y, r - 1.8, r / 1.45 - 1.3) & CH] = DK; v[ell(x, y, r * .42, r * .3)] = HOT
def waves(v, x, y, s):
    for q in (13, 17, 21): d = np.hypot(X - x, (Y - y) * 1.45); v[(np.abs(d - q) < .8) & ((X - x) * s > np.abs(Y - y) * 1.3)] = LT
def tape(v, x, y):
    b = rect(x, y, x + 27, y + 13); v[grow(b)] = DK; v[b] = LT; v[rect(x + 1, y + 1, x + 26, y + 12)] = MD; v[rect(x + 5, y + 3, x + 22, y + 9)] = LT
    for q in (9, 18): v[ell(x + q, y + 5.6, 3, 2.2)] = DK; v[ell(x + q, y + 5.6, 1.2, .8)] = HOT
    v[rect(x + 7, y + 10, x + 20, y + 13)] = DK
def page(k):
    p = Pic(); v = p.v; write(v, 'WHERE THE SOUND GOES', 4, 1); write(v, '%d OF 3' % (k + 1), 102, 1); v[7] = LT; v[8, ::2] = MD
    if k == 0: cone(v, 16, 19); waves(v, 16, 19, 1)
    elif k == 1: tape(v, 8, 12)
    else: cone(v, 10, 17, 7.5); tape(v, 14, 16)
    write(v, NAMES[k], 46, 11); [write(v, q, 46, 18 + 6 * i) for i, q in enumerate(ABOUT[k])]
    v[ROW0 - 1] = MD
    for i, s in enumerate(TESTS): write(v, s, 12, ROW0 + 1 + 6 * i)
    return v
if __name__ == '__main__':
    from PIL import Image
    from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); s = Image.new('RGB', (3 * 520, 336)); [s.paste(Image.fromarray(PAL[0][page(k)]).resize((512, 336), 0), (k * 520, 0)) for k in range(3)]; s.save('build/soundpage.png')
