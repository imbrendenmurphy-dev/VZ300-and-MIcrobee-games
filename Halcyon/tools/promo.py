"""The pictures and films for publishing: showcase/ and video/, out of recordings in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | gif | video FIELD | film NAME FIELD OUT        (moments picked below are fields of those recordings: look again after filming anew)
rec: the attract show from switching the machine on, with the VZ's own borders and its speaker (tests/promo/rec.txt)
g0a ... g8c: the whole game, played with keys alone, a step at a time by tests/promo.py"""
import sys, os, zlib, glob, subprocess, wave; import numpy as np; from PIL import Image, ImageDraw
P = 'build/promo/'; O = 'showcase/'
def fields(fn, want, crop=True):
    """-> (field, picture) for each field wanted; read bit by bit: a whole game is gigabytes"""
    z = zlib.decompressobj(-15); f = open(P + fn + '.vid', 'rb'); b = bytearray(); at = 0; want = set(want); top = max(want)
    def need(n):
        nonlocal b, at
        if len(b) - at < n:
            b = b[at:]; at = 0
            while len(b) < n:
                q = f.read(1 << 18)
                if not q: b += z.flush(); break
                b += z.decompress(q)
    need(10); w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little'); at = 10; pal = [0] * 768; n = w * h; last = None; k = 0; x, y = (w - 256) // 2, (h - 192) // 2
    while k <= top:
        need(1 + n)
        if at >= len(b) or b[at] == 255: break
        c = b[at]
        if c == 2: pal[b[at + 1] * 3:b[at + 1] * 3 + 3] = b[at + 2:at + 5]; at += 5; continue
        if c == 1: last = bytes(b[at + 1:at + 1 + n]); at += 1 + n
        else: at += 1
        if k in want: i = Image.frombytes('P', (w, h), last); i.putpalette(pal); i = i.convert('RGB'); yield k, i.crop((x, y, x + 256, y + 192)) if crop else i
        k += 1
def index(fn, step=250, first=0, last=10 ** 6, cols=16):
    fs = list(fields(fn, range(first, last, step))); S = Image.new('RGB', (cols * 132, -(-len(fs) // cols) * 100)); d = ImageDraw.Draw(S)
    for n, (k, i) in enumerate(fs): S.paste(i.resize((128, 96)), (n % cols * 132, n // cols * 100)); d.text((n % cols * 132 + 2, n // cols * 100 + 1), str(k), fill='white', stroke_width=1, stroke_fill='black')
    S.save(P + 'index_%s.png' % fn); print(len(fs), S.size)
STILLS = {'attract_01_the_moon_rises': ('rec', 880), 'attract_02_tied_to_the_sea': ('rec', 950), 'attract_03_down_the_rope': ('rec', 1010), 'attract_04_the_drowned_ring': ('rec', 1200),
          'attract_05_a_knot_comes_loose': ('rec', 1400), 'attract_06_the_tide_runs_wild': ('rec', 1510), 'attract_07_out_to_sea': ('rec', 1700), 'attract_08_land_ahead': ('rec', 1900),
          'attract_09_tamber': ('rec', 1990), 'attract_10_a_guardian': ('rec', 2300), 'attract_11_title': ('rec', 3000), 'attract_12_the_moon_is_tied': ('rec', 3850),
          'attract_13_five_knots': ('rec', 4250), 'attract_14_somebody_is_untying_them': ('rec', 4400), 'attract_15_the_tides_run_wild': ('rec', 4600), 'attract_16_your_grandad': ('rec', 4850),
          'attract_17_only_you': ('rec', 5250), 'attract_18_catch_the_curls': ('rec', 7030), 'attract_19_the_sword': ('rec', 7530), 'attract_20_the_conch': ('rec', 7780),
          'game_01_callow': ('g0a', 2000), 'game_02_the_conch': ('g0a', 2400), 'game_03_grandads_sword': ('g0a', 3000), 'game_04_catch_the_gusts': ('g0a', 4640),
          'game_05_gull_rock': ('g0a', 5300), 'game_06_the_sea_goes_out': ('g0a', 6100), 'game_07_the_cave': ('g0a', 6800), 'game_08_a_whale_by_night': ('g0a', 9500),
          'game_09_her_tail': ('g0a', 9700), 'game_10_home': ('g0a', 11200), 'game_11_the_lamp': ('g0a', 12700), 'game_12_callow_light': ('g0a', 13000),
          'game_13_the_last_post': ('g1b', 1300), 'game_14_fishing': ('g1c', 6600), 'game_15_old_tom_wakes': ('g2c', 1400), 'game_16_tamber': ('g3a', 4400),
          'game_17_the_drowned_stair': ('g3b', 3000), 'game_18_the_bailiff': ('g3b', 5900), 'game_19_a_knot_is_tied': ('g3b', 8000), 'game_20_whistle_rock': ('g4b', 1300),
          'game_21_old_bellows': ('g4b', 5120), 'game_22_gloam': ('g5a', 7400), 'game_23_the_lamp_works': ('g5b', 1420), 'game_24_the_snuffer': ('g5b', 4300),
          'game_25_the_perpetua': ('g6a', 5660), 'game_26_the_bosun': ('g6b', 5445), 'game_27_the_kiln': ('g7b', 1425), 'game_28_the_keeper': ('g7b', 4950),
          'game_29_the_sea_goes_out_altogether': ('g8a', 2000), 'game_30_the_long_ebb': ('g8a', 2800), 'game_31_the_bones': ('g8a', 4400), 'game_32_the_loose_end': ('g8b', 2320)}
CLIPS = [('rec', 860, 950), ('rec', 2990, 3080), ('g0a', 2330, 2560), ('g0a', 4560, 4680), ('g0a', 5200, 5320), ('g0a', 6010, 6180), ('g0a', 9420, 9540), ('g0a', 9660, 9720), ('g2c', 1340, 1440), ('g3b', 5860, 6010), ('g5a', 7330, 7440), ('g5b', 4240, 4330), ('g0a', 7830, 7960), ('g8a', 1960, 2060), ('g0a', 12960, 13060)]
def grab(want):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: return {(f, k): i for f, L in e.map(lambda f: (f, list(fields(f, [k for g, k in want if g == f]))), sorted({f for f, _ in want})) for k, i in L}
def stills():
    [os.remove(f) for k in ('attract', 'game') for f in glob.glob(O + k + '_*.png')]; g = grab(set(STILLS.values()))
    for n, m in STILLS.items(): g[m].resize((768, 576), 0).quantize(16).save(O + n + '.png', optimize=True)
    for kind in ('attract', 'game'):
        ns = [n for n in STILLS if n.startswith(kind)]; S = Image.new('RGB', (4 * 260 - 4, -(-len(ns) // 4) * 196 - 4))
        for k, n in enumerate(ns): S.paste(g[STILLS[n]], (k % 4 * 260, k // 4 * 196))
        S.quantize(16).save(O + kind + '_sheet.png', optimize=True)
def gif(step=4, wide=512):
    want = [(f, k) for f, a, b in CLIPS for k in range(a, b, step)]; g = grab(set(want)); cols = []; out = []; t = []
    for m in want:
        im = g[m]; cols += [c for _, c in im.getcolors(256) if c not in cols]
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += step * 20
        else: out.append(im); t.append(step * 20)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768]); fr = [i.quantize(palette=pal, dither=0).resize((wide, wide * 3 // 4), 0) for i in out]
    fr[0].save(O + 'showcase.gif', save_all=True, append_images=fr[1:], duration=t, loop=0, optimize=False, disposal=1); print('showcase.gif', len(fr), 'pictures', sum(t) / 1000, 's', len(cols), 'colours', os.path.getsize(O + 'showcase.gif') / 1e6, 'MB')
def video(end, out='video/HALCYON-attract.mp4', scale=4, src='rec', bits=12000000):
    """end: the field to stop at.  Exactly 50 fields a second (a VZ: 50.18)"""
    r = wave.open(P + src + '.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float)[::r.getnchannels()]; n = sum(1 for _ in fields(src, range(10 ** 5))); m = end * 960; print('%.2f fields a second recorded' % (n * r.getframerate() / len(x)))      # (sound and picture begin together: counted, not reckoned)
    y = np.interp(np.arange(m) * len(x) / (n * 960), np.arange(len(x)), x); y -= y[0]; k = np.exp(-2 * np.pi * 6 / 48000); z = np.empty_like(y); a = p = 0.      # what a loudspeaker does anyway: a level that stands still is silence
    for i, v in enumerate(y.tolist()): a = k * (a + v - p); p = v; z[i] = a
    z *= 26000 / abs(z).max(); o = wave.open(P + src + '48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(z.astype(np.int16), 2).tobytes()); o.close()
    w, h = next(fields(src, [0], False))[1].size; Image.new('RGB', (w * scale, h * scale)).save(P + src + '_plate.png'); open(P + src + '_plan.txt', 'w').write('%s%s.vid|0|%d|%s_plate.png|0|50\n' % (P, src, end, P + src))
    s = open('../FoxForce5_VZ300/tools/video.cs').read(); assert '2200000' in s; open(P + src + '_video.cs', 'w').write(s.replace('2200000', str(bits)))      # (more bits than its teaser: every picture is new)
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\promo\\' + src + '_video.exe', '-r:System.Drawing.dll', 'build\\promo\\' + src + '_video.cs'], check=True)
    subprocess.run(['build\\promo\\' + src + '_video.exe', P + src + '_plan.txt', P + src + '48.wav', out], check=True, stdout=subprocess.DEVNULL); print(out, end, 'fields', end / 50, 's', w * scale, h * scale, 'recorded sound %.2f s' % (len(x) / r.getframerate()), os.path.getsize(out) / 1e6, 'MB')
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[2:]; {'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'gif': gif, 'video': lambda: video(int(a[0])), 'film': lambda: video(int(a[1]), 'video/HALCYON-%s.mp4' % a[2], 3, a[0], 3000000)}[sys.argv[1]]()
