"""Under water, the fish, the chart.   py tools/fish.py -> build/look_fish.png.   Drawn in the sea's day colours (0 buff 1 cyan 2 magenta 3 orange); by night N is what they become"""
import numpy as np, math, os, sys, random
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'tools')
import art as A
M = A.M; K = dict(L=2, S=0, O=3, C=1); H = 56; N = A.NIGHT
def fig(s):
    q = s.split(); w = max(map(len, q)); assert all(len(r) == w for r in q), q; a = np.full((len(q), (w + 3) // 4 * 4), 255, np.uint8); o = (a.shape[1] - w) // 2
    for j, r in enumerate(q):
        for i, c in enumerate(r):
            if c != '.': a[j, o + i] = K[c]
    return a
def baron():
    a = np.full((17, 36), 255, np.uint8); x, y = np.meshgrid(np.arange(36), np.arange(17)); b = ((x - 21) / 13.) ** 2 + ((y - 8) / 6.) ** 2 < 1; t = (x < 10) & (np.abs(y - 8) < 1.5 + (9 - x) * .75) & (x > 0); f = (np.abs(x - 19) < 7 - np.abs(y - 1) * 1.) & (y < 4) & (y > 0); m = b | t | f
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[m] = 3; a[m & (y > 9) & ((x + y) % 2 == 0)] = 0; a[t & (x % 3 == 0)] = 2; a[e] = 2; a[5:8, 27:30] = 0; a[6, 28] = 2; a[10, 28:33] = 2; a[11, 27] = 2; a[4, 26:31] = 2; a[7:11, 20] = 2; a[8:10, 21] = 2                 # one eyebrow
    return a
# name, drawing (looking right), how fast (quarters of a dot a picture), how shy (0 to 7), how strong (1 to 5), pearls, from which row to which, what is said
FISH = [
    ('SPRAT', fig("LL...LLLL.. LSL.LSSSSL. .LSLSSSLSL LSL.LSSSSL. LL...LLLL..".replace('.LSLSSSLSL', '.LSLSSSLSSL')), 4, 1, 1, 1, 14, 34, ['A SPRAT. IT IS MOSTLY EYE.', 'ONE PEARL.']),
    ('MACKEREL', fig("LL......LLLLL... LSL..LLOLOLOLL.. LSSLLOLOLOLOOSLL .LSSSSSSSSSSSLSL LSSLLSSSSSSSSSSL LSL..LLSSSSSLL.. LL.....LLLLL...."), 7, 2, 2, 2, 16, 38, ['A MACKEREL. STRIPED, LIKE A', 'BATHER, AND AS COLD. TWO', 'PEARLS.']),
    ('FLOUNDER', fig("....LLLLLLLL.... L.LLOOSOOOOLLL.. OLLOSOOOOSOLSLSL L.LLOOOSOOOOOLL. ....LLLLLLLL...."), 3, 2, 2, 2, 44, 47, ['A FLOUNDER. BOTH EYES ON THE', 'SAME SIDE: YOURS. TWO PEARLS.']),
    ('SOUPFISH', fig(".....LLLLL.... LL.LLSSSSSLL.. LSLLSCSCSSSSL. LSSLSSSSSSLSSL .LSSCSCSCSSSSL LSSLSSSSSSSLL. LSLLSCSCSSSSL. LL.LLSSSSSLL.. .....LLLLL...."), 4, 1, 2, 0, 22, 40, ['A SOUPFISH! IT GLOWS, FAINTLY,', 'LIKE A SHY LAMP. SOMEBODY', 'WANTS THIS.']),
    ('EEL', fig(".LLL......LLLL......LLL. LOOOLL..LLOOOOLL..LLOSOL LLLOOOLLOOOLLOOOLLOOOOOL ..LLOOOOOLL..LLOOOOOLLL. ....LLLLL......LLLLL...."), 5, 3, 3, 3, 30, 44, ['AN EEL. THERE IS A GOOD DEAL', 'OF IT, AND NONE OF IT IS', 'PLEASED. THREE PEARLS.']),
    ('PUFFER', fig("....L..L..L... ...LLLLLLLL.L. LL.LSOSOSOSLL. LSLSOSOSOSSSSL .LSOSOSOSOSLSL LSLSOSOSOSSSSL LL.LSSSSSSSLL. ...LSSSSSSLL.L ....LLLLLL.... ....L..L..L..."), 2, 1, 2, 3, 16, 36, ['A PUFFER. HOLD IT AWAY FROM', 'THE FACE. IT IS HOLDING ITS', 'BREATH AT YOU. THREE PEARLS.']),
    ('OLD BOOT', fig("LLLLLL.... LOOOOL.... LLLLLL.... .LOOOL.... .LOOOLLL.. .LOOOOOOL. .LOOOOOOOL .LLLLLLLLL .LL..LLLL."), 0, 0, 1, 0, 44, 46, ['A BOOT. LEFT FOOT, SIZE NINE.', 'THERE IS A CRAB IN IT, WHO', 'WAS THERE FIRST.']),
    ('THE BARON', baron(), 3, 4, 4, 15, 26, 38, ['THE BARON! HE LOOKS AT YOU AS', 'IF YOU OWED HIM RENT. YOU LET', 'HIM GO. HE LEAVES 15 PEARLS.'])]
SP, MA, FL, SO, EE, PU, BO, BA = range(8)
# who comes by: from the shore by day, by night; from the boat by day, by night
WHO = [[SP, MA, FL, SP, PU, BO, MA, FL], [SO, SP, EE, SO, FL, SP, SO, BO], [MA, SP, PU, MA, SP, BA, PU, BO], [SO, EE, MA, SP, EE, BA, SO, MA]]
def wag(a, k):
    """its tail, the other way"""
    b = a.copy()
    if k == BO: return b
    n = 4 if k not in (EE, BA) else 8
    if k == EE: return a[::-1].copy()
    b[:, :n] = 255; b[1:, :n] = a[:-1, :n]; b[1:, n // 2:n] = np.where(a[1:, n // 2:n] != 255, a[1:, n // 2:n], b[1:, n // 2:n]); return b
def pics(k): a = FISH[k][1]; b = wag(a, k); return [a, b, a[:, ::-1], b[:, ::-1]]
LURE = fig(".LL. LOOL LSSL .LL. .L.. LL..")
xx, yy = np.meshgrid(np.arange(128), np.arange(H)); TX = np.tile(M.BAY, (H // 4, 32)); CHK = (xx + yy) & 1 == 0
def water(f, boat, night):
    """picture f of 4"""
    r = random.Random(3); a = f * math.pi / 2; I = np.full((H, 128), 1, np.uint8); top = 6
    if night: I[:] = 2; I[(yy > top) & (yy < 30) & (np.abs((xx + yy * .7 + math.sin(a) * 2) % 47 - 20) < 3) & (TX > .55 + yy * .012)] = 0; I[(TX > 1.75 - yy * .02)] = 1
    else:
        ray = (np.abs((xx + yy * .8 + math.sin(a) * 2) % 41 - 18) < 5 - yy * .05); I[ray & (TX > .35 + yy * .014)] = 0; I[(yy > 32) & (TX < (yy - 32) / 44.)] = 2
    I[:top] = 2 if night else 0; w = top + np.round(np.sin(xx * .22 + a) * .8).astype(int); I[(yy >= w) & (yy < top + 1)] = 1 if night else 1; I[(yy == w)] = 1 if night else 2
    if night: [I.__setitem__((r.randint(0, 3), r.randint(0, 127)), 1) for _ in range(16)]
    fl = 49 + np.sin(xx * .05 + 1) * 1.6 + np.sin(xx * .13) * .8; m = yy > fl; I[m] = 3; I[m & (TX > .62)] = 1 if night else 0; I[m & (yy < fl + 1)] = 1 if night else 2; I[m & (TX < .1)] = 2
    for i in range(13):                                                                 # weed, that sways
        x = (i * 41 + 7) % 128; h = 6 + (i * 7) % 11; b = 51
        for j in range(h): q = int(round(x + math.sin(j * .42 + a + i) * (.4 + j * .16))); I[b - j, q % 128] = (0 if night else 2) if i % 3 else 3; j % 3 == 1 and I.__setitem__((b - j, (q + (1 if j % 2 else -1)) % 128), (0 if night else 2) if i % 3 else 3)
    for x, s in ((22, 7), (101, 9)): q = ((xx - x) / s) ** 2 + ((yy - 51) / (s * .55)) ** 2 < 1; I[M.rim(q)] = 2; I[q] = 2 if not night else 3; I[q & CHK & (xx < x)] = 3 if not night else 1
    for i in range(5): x, y = (i * 29 + 12) % 128, 46 - (i * 13 + f * 3) % 38; I[y, x] = 0 if not night else 1                                                   # bubbles
    if boat: q = (yy < 11 - np.abs(xx - 64) ** 2 * .012) & (np.abs(xx - 64) < 17) & (yy > 1); I[M.rim(q)] = 2 if not night else 1; I[q] = 3; I[q & (yy % 3 == 0)] = 2
    else:
        I[1:4, 58:128] = 3; I[4, 58:128] = 2; I[1:4, 58:128:6] = 2; I[0, 58:128] = 2 if not night else 1
        for x in (76, 114): I[4:52, x:x + 4] = 2; I[4:52, x + 1:x + 3] = 3; I[6:52, x + 1][::3] = 2; I[7, x - 1:x + 5] = 1 if night else 0
    return I
AT = None
def spot(x, y): return x * 5 // 256 + 2, (6300 - y) * 9 // 1024 + 1            # (extra.asm: whereami)
def book():
    I = np.zeros((H, 128), np.uint8)
    for i in range(4):
        for j in range(2): x, y = i * 32, j * 28; I[y, x:x + 32] = 2; I[y + 27, x:x + 32] = 2; I[y:y + 28, x] = 2; I[y:y + 28, x + 31] = 2; I[y + 3:y + 18, x + 3:x + 29] = np.where(CHK[y + 3:y + 18, x + 3:x + 29] & (TX[y + 3:y + 18, x + 3:x + 29] > .6), 1, 0)
    return I

SAILB = fig("...L.... ..LOL... .LOOL... LOOOL... ...L.... LLLLLLL. .LLLLL..")
HERE = fig("LLLLLLLLL. LOOOOOOOL. .LOOOOOL.. ..LOOOL... ...LOL.... ....L.....")
BIRDY = fig("..LLL... .LSOLL.. OOLLLLL. .LOOSLLL ..LOOLL. ...LL...")          # Tuppence, on the map
PIP = fig("LLLL LOOL LOOL LLLL")                                                # which way we sail
STAR = fig("....O..... ..O.O.O... ...OOO.... OOOOOOOOO. ...OOO.... ..O.O.O... ....O.....")
if __name__ == '__main__':
    from PIL import Image
    import chart as CH; S = [water(0, True, False), water(1, False, False), water(2, True, True), water(3, False, True), CH.chart()[0], book()]
    def put(I, a, x, y, n=False): t = I[y:y + a.shape[0], x:x + a.shape[1]]; m = a != 255; t[m] = np.array(N)[a.clip(0, 3)][m] if n else a[m]
    for q in (0, 2):
        for k in range(8): put(S[q + k % 2], pics(k)[k % 4], 2 + (k // 2) * 29, [18, 34][(k // 2) % 2], q == 2)
    for k in range(8): a = pics(k)[0]; put(S[5], a, min(128 - a.shape[1], k % 4 * 32 + 16 - a.shape[1] // 2), k // 4 * 28 + 11 - a.shape[0] // 2)
    P = [M.PAL[1], M.PAL[1], M.PAL[0], M.PAL[0], M.PAL[1], M.PAL[1]]; im = [np.repeat(np.repeat(np.array(p, np.uint8)[i], 9, 0), 6, 1) for i, p in zip(S, P)]; Image.fromarray(np.concatenate([np.concatenate(im[i:i + 2], 1) for i in (0, 2, 4)])).save('build/look_fish.png')
