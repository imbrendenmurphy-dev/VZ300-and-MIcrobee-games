"""The pictures and films for publishing: showcase/ and video/, out of recordings in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | gif | video FIELD | film NAME FIELD OUT        (moments picked below are fields of those recordings: look again after filming anew)
rec: the attract show from switching the machine on, with the VZ's own borders and its speaker (tests/promo/rec.txt)
play: the whole game, played with keys alone by tests/whole.py, seed 3   (FILM=build/promo/play.vid py tests/whole.py 3)
more: what that player never does: py tests/promo.py"""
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
STILLS = {'attract_01_bats': ('rec', 675), 'attract_02_a_castle_without_a_lord': ('rec', 1080), 'attract_03_a_bell_without_a_ringer': ('rec', 1200), 'attract_04_all_the_way_down': ('rec', 1500),
          'attract_05_ilse_varr': ('rec', 1868), 'attract_06_long_enough': ('rec', 1962), 'attract_07_they_heard_it_too': ('rec', 2175), 'attract_08_the_lord': ('rec', 2400),
          'attract_09_title': ('rec', 2850), 'attract_10_the_hundred_years': ('rec', 3720), 'attract_11_fifteen_candles': ('rec', 4200), 'attract_12_the_bell_ringer': ('rec', 4440),
          'attract_13_awake': ('rec', 5660), 'attract_14_duck_the_lance': ('rec', 6930), 'attract_15_so_many_rooms': ('rec', 7600), 'attract_16_it_all_turns_over': ('rec', 7950),
          'attract_17_the_turned_keep': ('rec', 8475), 'attract_18_the_last_waltz': ('rec', 9390), 'attract_19_the_drowned': ('rec', 9900), 'attract_20_the_moth': ('rec', 11400),
          'attract_21_the_hound': ('rec', 11850), 'attract_22_the_glasshouse': ('rec', 12525), 'attract_23_the_catacombs': ('rec', 12750), 'attract_24_the_outer_wall': ('rec', 13200),
          'game_01_the_keep': ('play', 560), 'game_02_strike_under_the_shield': ('play', 632),
          'game_03_the_organist': ('play', 1560), 'game_04_up_the_chain': ('play', 3750), 'game_05_the_cook': ('play', 6060), 'game_06_the_last_waltz': ('play', 10500),
          'game_07_the_librarian': ('play', 12500), 'game_08_the_portrait': ('play', 14500), 'game_09_the_ossuary': ('play', 24260), 'game_10_the_clock_tower': ('play', 36780),
          'game_11_the_escapement': ('play', 34500), 'game_12_ring_the_bell': ('play', 37014), 'game_13_it_turns_over': ('play', 37110), 'game_14_the_clock_tower_turned': ('play', 37502),
          'game_15_the_great_bell_turns': ('play', 54000), 'game_16_the_glasshouse': ('play', 63022), 'game_17_the_gardeners_wife': ('play', 65250), 'game_18_in_front_of_the_moon': ('play', 72008),
          'game_19_the_index': ('play', 79500), 'game_20_as_a_moth': ('play', 85014), 'game_21_the_gargoyle': ('play', 94228), 'game_22_the_prompter': ('play', 96472),
          'game_23_the_drowned': ('play', 104750), 'game_24_the_hound': ('shape', 60), 'game_25_the_lord': ('play', 110750), 'game_26_the_theatre_turned': ('play', 114500),
          'game_27_the_whole_castle': ('more', 330), 'game_28_coffin_to_coffin': ('more', 1230)}
CLIPS = [('rec', 1010, 1100), ('rec', 1858, 1900), ('rec', 2790, 2900), ('play', 500, 640), ('play', 1500, 1610), ('play', 37000, 37200), ('play', 37470, 37550), ('play', 5990, 6090), ('play', 63000, 63090), ('more', 985, 1190), ('play', 94200, 94290), ('shape', 30, 114), ('play', 34700, 34790), ('play', 84966, 85060), ('play', 96440, 96540), ('play', 24196, 24290), ('play', 110700, 110790)]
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
def video(end, out='video/TENEBRAE-attract.mp4', scale=4, src='rec', bits=12000000):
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
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[2:]; {'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'gif': gif, 'video': lambda: video(int(a[0])), 'film': lambda: video(int(a[1]), 'video/TENEBRAE-%s.mp4' % a[2], 3, a[0], 3000000)}[sys.argv[1]]()
