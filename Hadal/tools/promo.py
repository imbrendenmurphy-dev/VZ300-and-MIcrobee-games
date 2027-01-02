"""The pictures and the film for publishing: showcase/ and video/, out of the recordings of tests/promo.py in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | panels | gif | video        (the moments below are fields of those recordings: look again after filming anew)
Nothing is retouched: every picture is the screen as the VZ made it, every sound is its speaker."""
import sys, os, zlib, glob, subprocess, wave; import numpy as np; from PIL import Image, ImageDraw
P = 'build/promo/'; O = 'showcase/'
def raw(fn, want):
    """-> (field, w, h, palette, dots) for each field wanted"""
    z = zlib.decompressobj(-15); f = open(P + fn + '.vid', 'rb'); b = bytearray(); at = 0; want = set(want); top = max(want)
    def need(n):
        nonlocal b, at
        if len(b) - at < n:
            b = b[at:]; at = 0
            while len(b) < n:
                q = f.read(1 << 18)
                if not q: b += z.flush(); break
                b += z.decompress(q)
    need(10); w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little'); at = 10; pal = [0] * 768; n = w * h; last = None; k = 0
    while k <= top:
        need(1 + n)
        if at >= len(b) or b[at] == 255: break
        c = b[at]
        if c == 2: pal[b[at + 1] * 3:b[at + 1] * 3 + 3] = b[at + 2:at + 5]; at += 5; continue
        if c == 1: last = bytes(b[at + 1:at + 1 + n]); at += 1 + n
        else: at += 1
        if k in want: yield k, w, h, pal, last
        k += 1
def fields(fn, want, crop=True):
    for k, w, h, pal, d in raw(fn, want): i = Image.frombytes('P', (w, h), d); i.putpalette(pal); i = i.convert('RGB'); x, y = (w - 256) // 2, (h - 192) // 2; yield k, i.crop((x, y, x + 256, y + 192)) if crop else i
def index(fn, step=250, first=0, last=10 ** 5, cols=12, z=1):
    fs = list(fields(fn, range(first, last, step))); S = Image.new('RGB', (cols * 132 * z, -(-len(fs) // cols) * 100 * z)); d = ImageDraw.Draw(S)
    for n, (k, i) in enumerate(fs): S.paste(i.resize((128 * z, 96 * z)), (n % cols * 132 * z, n // cols * 100 * z)); d.text((n % cols * 132 * z + 2, n // cols * 100 * z + 1), str(k), fill='white', stroke_width=1, stroke_fill='black')
    S.save(P + 'index_%s.png' % fn); print(len(fs), S.size)
STILLS = {'attract_01_the_sea_is_six_miles_deep': ('rec', 250), 'attract_02_nobody_has_seen_the_floor': ('rec', 375), 'attract_03_going_down': ('rec', 780), 'attract_04_two_miles': ('rec', 875), 'attract_05_one_lamp_is_left': ('rec', 1375), 'attract_06_something_looks_back': ('rec', 1625),
          'attract_07_title': ('rec', 2375), 'attract_08_every_harbour_had_its_lights': ('rec', 2910), 'attract_09_then_came_a_night_without': ('rec', 3250), 'attract_10_they_did_not_burn_down': ('rec', 3750), 'attract_11_something_keeps_them': ('rec', 3875), 'attract_12_how_to_steer': ('rec', 5375),
          'attract_13_hit_them_where_it_glows': ('rec', 6375), 'attract_14_you_choose_the_way': ('rec', 6660), 'attract_15_it_came_from_below': ('rec', 7750), 'attract_16_a_fleet_went_out_to_see': ('rec', 8000), 'attract_17_the_fleet_went_down': ('rec', 8250), 'attract_18_it_shines_with_our_lamps': ('rec', 8500),
          'attract_19_take_what_floats_down': ('rec', 8875), 'attract_20_these_are_not_friends': ('rec', 9375), 'attract_21_they_built_it_a_boat': ('rec', 11875), 'attract_22_the_lantern': ('rec', 12625), 'attract_23_the_prism': ('rec', 13250), 'attract_24_the_one_below': ('rec', 13625),
          'game_01_the_drowned_quarter': ('m1', 500), 'game_02_the_last_train': ('w1', 1708), 'game_03_the_nave': ('w1', 2400), 'game_04_swallowed': ('m1', 3700), 'game_05_inside_it': ('m1', 4300), 'game_06_out_the_other_end': ('m1', 5500), 'game_07_the_lantern': ('m1', 7300), 'game_08_a_lost_lantern': ('l1', 87),
          'game_09_the_iron_grave': ('m2', 660), 'game_10_the_hold': ('m2', 1800), 'game_11_moored_not_forgotten': ('m2', 2500), 'game_12_the_screws': ('m2', 4050), 'game_13_the_dry_dock': ('m2', 5400), 'game_14_the_hermit': ('m2', 6600), 'game_15_the_chimneys': ('m3', 500), 'game_16_it_goes_straight_down': ('w3', 2160),
          'game_17_the_fire': ('w3', 2602), 'game_18_basalt': ('m3', 4600), 'game_19_the_worm': ('m3', 7000), 'game_20_the_glass_forest': ('m4', 600), 'game_21_their_light_burns': ('m4', 2400), 'game_22_the_prism': ('m4', 6200), 'game_23_the_prism_opens': ('m4', 7080), 'game_24_the_works': ('m5', 600),
          'game_25_the_furnace': ('m5', 2096), 'game_26_the_line': ('m5', 3100), 'game_27_the_saws': ('m5', 5300), 'game_28_the_engine': ('m5', 6600), 'game_29_hadal': ('m6', 750), 'game_30_drifters': ('m6', 2200), 'game_31_something_red': ('m6', 2710), 'game_32_the_walls_look_back': ('m6', 4600), 'game_33_the_one_below': ('m6', 6300)}
KINDS = ('attract', 'game')
# ---------------------------------------------------------------- upright panels for sharing, 1080 x 1350 (4:5): the game's own name, letters and colours; six screens at exactly two times, untouched
GREEN, GREY = [(76, 58, 180), (193, 229, 0), (48, 210, 0)], [(200, 78, 240), (191, 200, 173), (65, 175, 113)]                          # ground, letters, lines
PANELS = [('1_attract', GREEN, 'FILM WITH MUSIC, OFF THE SD CARD', 'attract_01 attract_03 attract_06 attract_07 attract_13 attract_21'), ('2_story', GREEN, 'EVERY HARBOUR HAD ITS LIGHTS', 'attract_08 attract_10 attract_11 attract_15 attract_16 attract_18'),
          ('3_drowned', GREEN, 'MILE ONE: THE DROWNED QUARTER', 'game_01 game_02 game_03 game_04 game_05 game_06'), ('4_iron', GREEN, 'MILE TWO: THE IRON GRAVE', 'game_09 game_10 game_11 game_12 game_13 game_14'),
          ('5_fire_and_glass', GREY, 'MILES THREE AND FOUR: FIRE AND GLASS', 'game_16 game_17 game_18 game_20 game_21 game_23'), ('6_works', GREEN, 'MILE FIVE: NOBODY TOLD IT TO STOP', 'game_24 game_25 game_26 game_27 game_28 attract_20'),
          ('7_below', GREEN, 'MILE SIX: NOTHING LIVES HERE', 'game_29 game_30 game_31 game_32 attract_24 game_33'), ('8_bosses', GREEN, 'SIX LIGHTS, AND WHO KEEPS THEM', 'game_07 game_14 game_19 game_22 game_28 game_33')]
def words(im, t, x, y, c, z):
    from paint import FONT; d = ImageDraw.Draw(im)
    for i, ch in enumerate(t):
        if ch == ' ': continue
        for r, q in enumerate(FONT[ch]):
            for k in range(3):
                if int(q) >> (2 - k) & 1: d.rectangle([x + (4 * i + k) * z, y + r * z, x + (4 * i + k + 1) * z - 1, y + (r + 1) * z - 1], fill=c)
def grab(want):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: return {(f, k): i for f, L in e.map(lambda f: (f, list(fields(f, [k for g, k in want if g == f]))), sorted({f for f, _ in want})) for k, i in L}
def stills():
    os.makedirs(O, exist_ok=True); [os.remove(f) for k in KINDS for f in glob.glob(O + k + '_*.png')]; g = grab(set(STILLS.values()))
    for n, m in STILLS.items(): g[m].resize((768, 576), 0).quantize(16).save(O + n + '.png', optimize=True)
    for kind in KINDS:
        ns = [n for n in STILLS if n.startswith(kind)]; S = Image.new('RGB', (4 * 260 - 4, -(-len(ns) // 4) * 196 - 4))
        for k, n in enumerate(ns): S.paste(g[STILLS[n]], (k % 4 * 260, k // 4 * 196))
        S.quantize(16).save(O + kind + '_sheet.png', optimize=True)
def panels():
    import film; L = film.LG; h, w = L.shape
    [os.remove(f) for f in glob.glob(O + 'panel_*.png')]; pick = {q: next(m for n, m in STILLS.items() if n.startswith(q)) for p in PANELS for q in p[3].split()}; g = grab(set(pick.values()))
    for fn, (bg, ink, line), head, ws in PANELS:
        S = Image.new('RGB', (1080, 1350), bg); d = ImageDraw.Draw(S); l = Image.new('RGB', (w, h), bg); [l.putpixel((x, y), ink if y < 13 or y < 17 and (x + y) % 2 else line) for y in range(h) for x in range(w) if L[y, x]]
        S.paste(l.resize((w * 4, h * 4), 0), (20, 10)); words(S, 'DICK SMITH VZ300', 1080 - 20 - 63 * 6, 20, ink, 6); words(S, '128K SD CARD', 1080 - 20 - 47 * 4, 62, line if bg == GREEN[0] else ink, 4)
        d.rectangle([20, 112, 1059, 115], fill=ink); words(S, head, 20, 125, ink, 5)
        for n, q in enumerate(ws.split()): x, y = 20 + n % 2 * 528, 160 + n // 2 * 397; S.paste(g[pick[q]].resize((512, 384), 0), (x, y)); d.rectangle([x - 2, y - 2, x + 513, y + 385], outline=line, width=2)
        S.save(O + 'panel_%s.png' % fn, optimize=True); print(fn, S.size)
GIF = [('rec', 1600, 1700), ('rec', 2240, 2400), ('m1', 430, 540), ('w1', 1690, 1790), ('m1', 3620, 3800), ('m1', 5430, 5540), ('m1', 7270, 7350), ('m2', 2420, 2520), ('m2', 4010, 4100), ('m2', 6560, 6640), ('w3', 2660, 2760), ('m3', 6980, 7060), ('m4', 2380, 2480), ('m4', 7000, 7100), ('m5', 540, 660), ('m5', 5250, 5340), ('m6', 2160, 2260), ('m6', 6270, 6390)]
def gif(step=4, wide=512):
    want = [(f, k) for f, a, b in GIF for k in range(a, b, step)]; g = grab(set(want)); cols = []; out = []; t = []
    for m in filter(g.__contains__, want):
        im = g[m]; cols += [c for _, c in im.getcolors(256) if c not in cols]
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += step * 20
        else: out.append(im); t.append(step * 20)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768]); fr = [i.quantize(palette=pal, dither=0).resize((wide, wide * 3 // 4), 0) for i in out]
    fr[0].save(O + 'showcase.gif', save_all=True, append_images=fr[1:], duration=t, loop=0, optimize=False, disposal=1); print('showcase.gif', len(fr), 'pictures', sum(t) / 1000, 's', len(cols), 'colours', os.path.getsize(O + 'showcase.gif') / 1e6, 'MB')
# ---------------------------------------------------------------- the film for YouTube: the whole round of the title, then pieces of the six miles.  A chapter: name, its pieces, fades in and out (fields)
FILM = [('The attract sequence', [('rec', 150, 17170)], 10, 30),
        ('Mile one: The Drowned Quarter', [('m1', 390, 590), ('w1', 1660, 1840), ('l1', 34, 184), ('m1', 3600, 3830), ('m1', 5400, 5560), ('m1', 7260, 7400), ('m1', 8880, 9070)], 10, 10),
        ('Mile two: The Iron Grave', [('m2', 580, 740), ('m2', 1660, 1850), ('m2', 2400, 2570), ('m2', 3960, 4140), ('m2', 5090, 5240), ('m2', 6460, 6640)], 10, 10),
        ('Mile three: The Chimneys', [('m3', 400, 560), ('w3', 2000, 2180), ('w3', 2560, 2760), ('m3', 4440, 4640), ('m3', 6960, 7130), ('m3', 8340, 8520)], 10, 10),
        ('Mile four: The Glass Forest', [('m4', 540, 700), ('w4', 1740, 1900), ('m4', 2380, 2560), ('m4', 6090, 6280), ('m4', 6980, 7120), ('m4', 7240, 7430)], 10, 10),
        ('Mile five: The Works', [('m5', 440, 660), ('m5', 2200, 2360), ('w5', 2220, 2400), ('m5', 3060, 3240), ('m5', 5240, 5360), ('m5', 6560, 6740)], 10, 10),
        ('Mile six: Hadal', [('m6', 740, 890), ('m6', 2170, 2330), ('m6', 2680, 2840), ('m6', 3960, 4100), ('m6', 4480, 4640), ('m6', 6230, 6430), ('m6', 7180, 7440)], 10, 75)]
def video(out='video/HADAL-youtube.mp4', bits=5000000, scale=4):
    """exactly 50 fields a second (a VZ: 49.86 in the recordings); sound and picture of a piece begin together"""
    os.makedirs('video', exist_ok=True); z = zlib.compressobj(1, zlib.DEFLATED, -15); f = open(P + 'film.vid', 'wb'); pal = {}; n = 0; plan = []; snd = []; X = {}; prev = None
    for name, ps, fi, fo in FILM:
        a = n; print('%d:%02d  %s' % (a // 3000, a // 50 % 60, name))
        for fn, p, q in ps:
            if fn not in X: r = wave.open(P + fn + '.wav'); X[fn] = (np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float)[::r.getnchannels()], sum(1 for _ in raw(fn, range(10 ** 5))), r.getframerate()); print('   ', fn, '%.2f fields a second recorded' % (X[fn][1] * X[fn][2] / len(X[fn][0])))
            x, c, _ = X[fn]; assert q <= c; m = (q - p) * 960; y = np.interp((np.arange(m) / 960 + p) * len(x) / c, np.arange(len(x)), x); y -= y.mean(); e = np.linspace(0, 1, 480); y[:480] *= e; y[-480:] *= e[::-1]; snd.append(y)
            for k, w, h, pl, d in raw(fn, range(p, q)):
                if prev is None: f.write(z.compress(b'VZVID1' + w.to_bytes(2, 'little') + h.to_bytes(2, 'little')))
                if d != prev or k == p:
                    t = bytearray(256)
                    for o in set(d):
                        cc = tuple(pl[o * 3:o * 3 + 3])
                        if cc not in pal: pal[cc] = len(pal); f.write(z.compress(bytes([2, pal[cc], *cc])))
                        t[o] = pal[cc]
                    f.write(z.compress(b'\1' + d.translate(bytes(t))))
                else: f.write(z.compress(b'\0'))
                prev = d; n += 1
        plan.append('%sfilm.vid|%d|%d|%sfilm_plate.png|%d|%d' % (P, a, n - a, P, fi, fo)); s = np.concatenate(snd[-len(ps):]); s[:fi * 960] *= np.linspace(0, 1, fi * 960); s[-fo * 960:] *= np.linspace(1, 0, fo * 960); snd[-len(ps):] = [s]
    f.write(z.compress(b'\xff') + z.flush()); f.close(); y = np.concatenate(snd); k = np.exp(-2 * np.pi * 6 / 48000); o = np.empty_like(y); a = p = 0.       # what a loudspeaker does anyway: a level that stands still is silence
    for i, v in enumerate(y.tolist()): a = k * (a + v - p); p = v; o[i] = a
    o *= 20000 / abs(o).max(); r = wave.open(P + 'film48.wav', 'wb'); r.setnchannels(2); r.setsampwidth(2); r.setframerate(48000); r.writeframes(np.repeat(o.astype(np.int16), 2).tobytes()); r.close()
    Image.new('RGB', (w * scale, h * scale)).save(P + 'film_plate.png'); open(P + 'film_plan.txt', 'w').write('\n'.join(plan) + '\n'); s = open('tools/video.cs').read(); assert '2200000' in s; open(P + 'film_video.cs', 'w').write(s.replace('2200000', str(bits)))
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\promo\\film_video.exe', '-r:System.Drawing.dll', 'build\\promo\\film_video.cs'], check=True)
    subprocess.run(['build\\promo\\film_video.exe', P + 'film_plan.txt', P + 'film48.wav', out], check=True, stdout=subprocess.DEVNULL); print(out, '%d:%02d' % (n // 3000, n // 50 % 60), w * scale, h * scale, os.path.getsize(out) / 1e6, 'MB')
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); a = sys.argv[2:]; {'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'panels': panels, 'gif': gif, 'video': video}[sys.argv[1]]()
