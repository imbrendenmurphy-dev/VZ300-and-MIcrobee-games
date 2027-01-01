"""The pictures and the film for publishing: showcase/ and video/, out of recordings in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | panels | gif | video FIRST END        (moments picked below are fields of those recordings: look again after filming anew)
The recordings: rec is the attract show from switching the machine on (vzemu tests/promo.txt); the rest are the test players at work (VIDEO=dbot1 py tests/dbot.py 1, and so on) and py tests/promo.py"""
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
def whole(fn, n=60, cols=10):
    c = sum(1 for _ in fields(fn, range(10 ** 6))); index(fn, max(1, c // n), 0, c, cols)
STILLS = {'attract_01_an_eye_opens': ('rec', 625), 'attract_02_everybody_calls_it_a_hill': ('rec', 1000), 'attract_03_nobody_ever_asked_the_hill': ('rec', 1275), 'attract_04_title': ('rec', 1750), 'attract_05_over_the_green_age': ('rec', 2500), 'attract_06_it_sleeps': ('rec', 2875),
          'attract_07_one_old_man_knew_better': ('rec', 3375), 'attract_08_he_drew_where_three_things_lie': ('rec', 3625), 'attract_09_so_he_tore_the_map': ('rec', 3875), 'attract_10_and_he_left_you_his_spade': ('rec', 4250), 'attract_11_over_the_grey_age': ('rec', 4875), 'attract_12_it_is_awake': ('rec', 5125),
          'attract_13_his_glass_turns_the_ages': ('rec', 5500), 'attract_14_the_crown_age': ('rec', 5875), 'attract_15_it_looks_back': ('rec', 6125), 'attract_16_it_walked_away': ('rec', 6375), 'attract_17_the_castle': ('rec', 6750), 'attract_18_over_the_crown_age': ('rec', 7125),
          'attract_19_the_kings_city': ('rec', 7600), 'attract_20_he_sent_men_for_its_red_glass': ('rec', 7790), 'attract_21_deep_down_the_shaft_breathes': ('rec', 8030), 'attract_22_nobody_told_the_king': ('rec', 8375), 'attract_23_the_hand': ('rec', 9050), 'attract_24_over_the_gone_age': ('rec', 9375),
          'game_01_home': ('ages_home', 30), 'game_02_a_scrap_of_the_old_map': ('bot1', 528), 'game_03_the_old_wood': ('ages_wood', 30), 'game_04_the_sand_turns': ('ages_wood', 84), 'game_05_the_river_bank_green': ('ages_river', 20), 'game_06_the_river_bank_crown': ('ages_river', 130), 'game_07_the_river_bank_grey': ('ages_river', 262), 'game_08_the_river_bank_gone': ('ages_river', 322),
          'game_09_the_sand_turns_back': ('ages_moor', 397), 'game_10_a_wreck_and_a_dry_ring': ('bot2', 1720), 'game_11_the_same_ring_in_the_green_age': ('bot2', 1892), 'game_12_the_last_scrap': ('bot3', 1681), 'game_13_a_bird_at_the_lookout': ('ride0', 207), 'game_14_away_over_the_green_age': ('ride0', 252), 'game_15_over_the_crown_age': ('ride2', 290), 'game_16_round_the_lookout': ('ride2', 420),
          'game_17_over_the_grey_age': ('ride1', 234), 'game_18_over_the_gone_age': ('ride3', 279), 'game_19_the_fisher_has_a_rope': ('side1', 1062), 'game_20_over_the_water': ('side4', 1044), 'game_21_plant_an_acorn': ('side2', 1975), 'game_22_climb_an_oak': ('side2', 3792), 'game_23_bees_have_moved_in': ('side9', 1782), 'game_24_the_stream_is_a_road': ('side8', 1782),
          'game_25_a_lamp_in_the_dark': ('side6', 994), 'game_26_lamplight_paint': ('side10', 2563), 'game_27_the_village_in_the_crown_age': ('side1', 2537), 'game_28_from_the_lookout': ('side5', 900), 'game_29_that_is_not_a_hill': ('bot4', 2184), 'game_30_it_is_awake': ('side5', 2736), 'game_31_strike_it_while_it_is_open': ('bot5', 1320), 'game_32_its_head_above_the_sea': ('side4', 2900),
          'inside_01_down_the_ear': ('later1', 936), 'inside_02_the_ear': ('dbot1', 6680), 'inside_03_the_lung': ('dbot2', 9040), 'inside_04_the_heart': ('dbot3', 5100), 'inside_05_the_hand': ('dbot4', 6932), 'inside_06_the_dream': ('dbot5', 5540), 'inside_07_bars_of_the_heart': ('dbot3', 1748), 'inside_08_the_dream_turned_over': ('dbot5', 7180)}
KINDS = ('attract', 'game', 'inside')
# ---------------------------------------------------------------- upright panels for sharing, 1080 x 1350 (4:5): the game's own name, letters and colours; six pictures at exactly two times, untouched
GREEN, GREY = [(76, 58, 180), (193, 229, 0), (48, 210, 0), (154, 50, 54)], [(200, 78, 240), (191, 200, 173), (65, 175, 113), (212, 127, 0)]      # ground, letters, lines, the lower half of the name
PANELS = [('1_attract', GREEN, 'FILM STRAIGHT OFF THE SD CARD', 'attract_04 attract_05 attract_17 attract_06 attract_18 attract_24'), ('2_story', GREY, 'NOBODY EVER ASKED THE HILL', 'attract_03 attract_07 attract_08 attract_10 attract_13 attract_16'),
          ('3_ages', GREEN, 'ONE LAND, FOUR AGES, ONE HOURGLASS', 'game_05 game_06 game_07 game_08 game_04 game_09'), ('4_land', GREEN, 'A WHOLE PAINTED LAND, AND NOT ONE TILE', 'game_01 game_03 game_02 game_10 game_27 game_28'),
          ('5_bird', GREY, 'WHISTLE, AND THE BIRD COMES', 'game_13 game_14 game_15 game_16 game_17 game_18'), ('6_time', GREEN, 'WHAT YOU DO NOW, CHANGES LATER', 'game_21 game_22 game_24 game_23 game_20 game_26'),
          ('7_hill', GREY, 'THAT IS NOT A HILL', 'game_29 game_30 game_31 game_32 attract_12 attract_15'), ('8_inside', GREY, 'FIVE PLACES INSIDE, AND WHO LIVES THERE', 'inside_02 inside_03 inside_04 inside_05 inside_06 inside_01')]
def words(im, t, x, y, c, z):
    from brush import F; d = ImageDraw.Draw(im)
    for i, ch in enumerate(t):
        for r, q in enumerate(F[ch]):
            for k in range(3):
                if int(q) >> (2 - k) & 1: d.rectangle([x + (4 * i + k) * z, y + r * z, x + (4 * i + k + 1) * z - 1, y + (r + 1) * z - 1], fill=c)
def panels():
    sys.path.insert(0, 'tools'); import sprites; L = sprites.logo()
    [os.remove(f) for f in glob.glob(O + 'panel_*.png')]; pick = {w: next(m for n, m in STILLS.items() if n.startswith(w)) for p in PANELS for w in p[3].split()}; g = grab(set(pick.values()))
    for fn, (bg, ink, line, low), head, ws in PANELS:
        S = Image.new('RGB', (1080, 1350), bg); d = ImageDraw.Draw(S); l = Image.new('RGB', (len(L[0]), len(L)), bg); [l.putpixel((x, y), {'Y': ink, 'R': low}[c]) for y, r in enumerate(L) for x, c in enumerate(r) if c in 'YR']      # (the dots of the VZ are as 1 to 1.5)
        S.paste(l.resize((l.width * 4, l.height * 6), 0), (12, 2)); words(S, 'DICK SMITH VZ300', 1080 - 20 - 63 * 6, 20, ink, 6); words(S, '128K SD CARD', 1080 - 20 - 47 * 4, 62, line if bg == GREEN[0] else ink, 4)
        d.rectangle([20, 112, 1059, 115], fill=ink); words(S, head, 20, 125, ink, 5)
        for n, w in enumerate(ws.split()): x, y = 20 + n % 2 * 528, 160 + n // 2 * 397; S.paste(g[pick[w]].resize((512, 384), 0), (x, y)); d.rectangle([x - 2, y - 2, x + 513, y + 385], outline=line, width=2)
        S.save(O + 'panel_%s.png' % fn, optimize=True); print(fn, S.size, l.size)
CLIPS = [('rec', 1440, 1680), ('ages_home', 440, 600), ('ages_wood', 20, 420), ('ride0', 180, 330), ('bot1', 2960, 3060), ('side4', 960, 1050), ('side6', 560, 680), ('later1', 880, 960), ('ride2', 380, 490), ('bot4', 2060, 2150), ('bot5', 1290, 1390), ('side2', 3730, 3800), ('dbot1', 6660, 6740), ('dbot2', 9020, 9110), ('dbot3', 5070, 5170), ('dbot4', 6900, 6960), ('ride3', 225, 330), ('rec', 5090, 5160)]
def grab(want):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: return {(f, k): i for f, L in e.map(lambda f: (f, list(fields(f, [k for g, k in want if g == f]))), sorted({f for f, _ in want})) for k, i in L}
def stills():
    [os.remove(f) for k in KINDS for f in glob.glob(O + k + '_*.png')]; g = grab(set(STILLS.values()))
    for n, m in STILLS.items(): g[m].resize((768, 576), 0).quantize(16).save(O + n + '.png', optimize=True)
    for kind in KINDS:
        ns = [n for n in STILLS if n.startswith(kind)]; S = Image.new('RGB', (4 * 260 - 4, -(-len(ns) // 4) * 196 - 4))
        for k, n in enumerate(ns): S.paste(g[STILLS[n]], (k % 4 * 260, k // 4 * 196))
        S.quantize(16).save(O + kind + '_sheet.png', optimize=True)
def gif(step=4, wide=512):
    want = [(f, k) for f, a, b in CLIPS for k in range(a, b, step)]; g = grab(set(want)); cols = []; out = []; t = []
    for m in filter(g.__contains__, want):
        im = g[m]; cols += [c for _, c in im.getcolors(256) if c not in cols]
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += step * 20
        else: out.append(im); t.append(step * 20)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768]); fr = [i.quantize(palette=pal, dither=0).resize((wide, wide * 3 // 4), 0) for i in out]
    fr[0].save(O + 'showcase.gif', save_all=True, append_images=fr[1:], duration=t, loop=0, optimize=False, disposal=1); print('showcase.gif', len(fr), 'pictures', sum(t) / 1000, 's', len(cols), 'colours', os.path.getsize(O + 'showcase.gif') / 1e6, 'MB')
def video(first, end, out='video/TORWAKE-attract.mp4', bits=12000000, scale=4, src='rec', fade=100):
    """from field first to end, exactly 50 fields a second (a VZ: 50.18), the last two seconds fading, sound too"""
    r = wave.open(P + src + '.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float)[::r.getnchannels()]; n = sum(1 for _ in fields(src, range(10 ** 5))); m = (end - first) * 960; R = r.getframerate(); print('%.2f fields a second recorded' % (n * R / len(x)))      # (sound and picture begin together: counted, not reckoned)
    y = np.interp((np.arange(m) / 960 + first) * len(x) / n, np.arange(len(x)), x); y -= y[0]; k = np.exp(-2 * np.pi * 6 / 48000); z = np.empty_like(y); a = p = 0.      # what a loudspeaker does anyway: a level that stands still is silence
    for i, v in enumerate(y.tolist()): a = k * (a + v - p); p = v; z[i] = a
    z *= 20000 / abs(z).max(); z[-fade * 960:] *= np.linspace(1, 0, fade * 960); o = wave.open(P + src + '48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(z.astype(np.int16), 2).tobytes()); o.close()
    w, h = next(fields(src, [0], False))[1].size; Image.new('RGB', (w * scale, h * scale)).save(P + src + '_plate.png'); open(P + src + '_plan.txt', 'w').write('%s%s.vid|%d|%d|%s_plate.png|10|%d\n' % (P, src, first, end - first, P + src, fade))
    s = open('tools/video.cs').read(); assert '2200000' in s; open(P + src + '_video.cs', 'w').write(s.replace('2200000', str(bits)))
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\promo\\' + src + '_video.exe', '-r:System.Drawing.dll', 'build\\promo\\' + src + '_video.cs'], check=True)
    subprocess.run(['build\\promo\\' + src + '_video.exe', P + src + '_plan.txt', P + src + '48.wav', out], check=True, stdout=subprocess.DEVNULL); print(out, (end - first) / 50, 's', w * scale, h * scale, os.path.getsize(out) / 1e6, 'MB')
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[2:]; {'whole': lambda: [whole(x) for x in a], 'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'panels': panels, 'gif': gif, 'video': lambda: video(int(a[0]), int(a[1]), bits=int(a[2]) if a[2:] else 12000000)}[sys.argv[1]]()
