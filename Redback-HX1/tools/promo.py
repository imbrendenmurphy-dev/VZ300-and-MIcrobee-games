"""The pictures and the film for publishing: showcase/ and video/, out of recordings in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | panels | gif | video FIRST END        (moments picked below are fields of those recordings: look again after filming anew)
rec: switching on, the attract round, fire, the map of the flights, the story, the briefing and the take-off, in one take (tests/promo.py rec)
f0 ... f10: the eleven flights, flown by the test pilot with the stick alone (tests/promo.py 0 1 ...); scenes: the other films and pages (tests/promo.py scenes)"""
import sys, os, zlib, glob, subprocess, wave; import numpy as np; from PIL import Image, ImageDraw
P = 'build/promo/'; O = 'showcase/'
def fields(fn, want, crop=True):
    """-> (field, picture) for each field wanted; read bit by bit"""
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
def index(fn, step=250, first=0, last=60000, cols=12):
    fs = list(fields(fn, range(first, last, step))); S = Image.new('RGB', (cols * 164, -(-len(fs) // cols) * 124)); d = ImageDraw.Draw(S)
    for n, (k, i) in enumerate(fs): S.paste(i.resize((160, 120)), (n % cols * 164, n // cols * 124)); d.text((n % cols * 164 + 2, n // cols * 124 + 1), str(k), fill='white', stroke_width=1, stroke_fill='black')
    S.save(P + 'index_%s.png' % fn); print(fn, len(fs), S.size)
def grab(want):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: return {(f, k): i for f, L in e.map(lambda f: (f, list(fields(f, [k for g, k in want if g == f]))), sorted({f for f, _ in want})) for k, i in L}
def look(out, want, cols=8):
    g = grab(set(want)); S = Image.new('RGB', (cols * 244, -(-len(want) // cols) * 184)); d = ImageDraw.Draw(S)
    for n, m in enumerate(want): S.paste(g[m].resize((240, 180)), (n % cols * 244, n // cols * 184)); d.text((n % cols * 244 + 2, n // cols * 184 + 1), '%s %d' % m, fill='white', stroke_width=1, stroke_fill='black')
    S.save(P + 'look_%s.png' % out)
STILLS = {'attract_01_loading': ('rec', 150), 'attract_02_strike_computer': ('rec', 450), 'attract_03_air_search': ('rec', 600), 'attract_04_terrain_scan': ('rec', 700), 'attract_05_locked': ('rec', 850),
          'attract_06_kill': ('rec', 1000), 'attract_07_the_hx1': ('rec', 1100), 'attract_08_turbines_cannon_rockets': ('rec', 1400), 'attract_09_gun_camera': ('rec', 1450), 'attract_10_hit': ('rec', 1600),
          'attract_11_the_enemy': ('rec', 1700), 'attract_12_out_of_the_sun': ('rec', 1900), 'attract_13_flyby': ('rec', 1950), 'attract_14_the_name_is_cut': ('rec', 2100), 'attract_15_title': ('rec', 2600), 'attract_16_demonstration': ('rec', 6400),
          'film_01_the_war_ended': ('rec', 6930), 'film_02_vulcan_kept_building': ('rec', 7130), 'film_03_no_soldiers': ('rec', 7360), 'film_04_no_orders': ('rec', 7430), 'film_05_the_coast': ('rec', 7760),
          'film_06_redback': ('rec', 8150), 'film_07_the_prototype': ('rec', 8240), 'film_08_briefing': ('rec', 8880), 'film_09_job_done': ('c4', 250), 'film_10_the_last_bunker': ('c4', 400), 'film_11_the_drowned_city': ('c4', 550), 'film_12_the_foundry': ('c7', 650),
          'game_01_red_coast': ('f0', 90), 'game_02_over_the_water': ('rec', 9830), 'game_03_the_oil_town': ('f0', 630), 'game_04_the_radar': ('f0', 900), 'game_05_radar_down': ('f0', 2564), 'game_06_black_wells': ('f1', 2716), 'game_07_the_refinery': ('f1', 1530),
          'game_08_the_canyon': ('f2', 1610), 'game_09_mayday': ('f2', 4340), 'game_10_the_convoy': ('f3', 1646), 'game_11_the_bridge': ('f3', 1796), 'game_12_the_harbour_town': ('f3', 2414), 'game_13_the_terraces': ('f4', 1992), 'game_14_the_bunker': ('f4', 2400),
          'game_15_the_temple': ('f4', 3740), 'game_16_the_strait': ('f5', 1452), 'game_17_low_over_a_ship': ('f5', 110), 'game_18_rooftops': ('f6', 360), 'game_19_people_on_the_roofs': ('f6', 850), 'game_20_over_the_roofs': ('f6', 1700),
          'game_21_dead_air': ('f7', 694), 'game_22_the_trench': ('f8', 822), 'game_23_the_overhang': ('f8', 2600), 'game_24_the_foundry': ('f9', 1952), 'game_25_a_core': ('f9', 5040), 'game_26_the_dome': ('f10', 6460), 'game_27_the_iron_general': ('f10', 7350), 'game_28_she_calls_for_help': ('f10', 8125),
          'menu_01_the_flights': ('s', 60), 'menu_02_options': ('s', 215), 'menu_03_whole_map': ('m', 90), 'menu_04_targets': ('m', 240), 'menu_05_look': ('m', 340), 'menu_06_pause': ('m', 470)}
KINDS = ('attract', 'film', 'game', 'menu')
def stills():
    [os.remove(f) for k in KINDS for f in glob.glob(O + k + '_*.png')]; g = grab(set(STILLS.values()))
    for n, m in STILLS.items(): g[m].resize((768, 576), 0).quantize(16).save(O + n + '.png', optimize=True)
    for kind in KINDS:
        ns = [n for n in STILLS if n.startswith(kind)]; S = Image.new('RGB', (4 * 260 - 4, -(-len(ns) // 4) * 196 - 4))
        for k, n in enumerate(ns): S.paste(g[STILLS[n]], (k % 4 * 260, k // 4 * 196))
        S.quantize(16).save(O + kind + '_sheet.png', optimize=True)
# ---------------------------------------------------------------- upright panels, 1080 x 1440: the game's own name, letters and colours; six pictures at exactly two times
BL, GR, YE, RE = (76, 58, 180), (48, 210, 0), (193, 229, 0), (156, 51, 50)
PANELS = [('1_attract', 'STRAIGHT FROM SWITCHING ON', 'attract', 'strike_computer terrain_scan turbines gun_camera out_of_the_sun title'), ('2_films', 'A STORY TOLD IN STREAMED FILM', 'film', 'war_ended no_soldiers the_coast redback prototype job_done'),
          ('3_red_coast', 'RED COAST, BLACK WELLS', 'game', 'over_the_water oil_town the_radar radar_down black_wells refinery'), ('4_jungle', 'THE CANYON, THE CONVOY, THE TEMPLE', 'game', 'the_canyon mayday the_convoy the_bridge terraces the_temple'),
          ('5_drowned_city', 'THE STRAIT AND THE DROWNED CITY', 'game', 'the_strait low_over_a_ship 18_rooftops people_on over_the_roofs dead_air'), ('6_foundry', 'THE TRENCH, THE FOUNDRY, THE GENERAL', 'game', 'the_trench the_overhang the_foundry a_core the_dome iron_general')]
def words(im, t, x, y, c, z):
    sys.path.insert(0, 'tools'); from scan import F; d = ImageDraw.Draw(im)
    for i, ch in enumerate(t):
        for r, q in enumerate(F[ch]):
            for k in range(3):
                if int(q) >> (2 - k) & 1: d.rectangle([x + (4 * i + k) * z, y + r * z, x + (4 * i + k + 1) * z - 1, y + (r + 1) * z - 1], fill=c)
def panels():
    [os.remove(f) for f in glob.glob(O + 'panel_*.png')]; pick = {(k, w): next(m for n, m in STILLS.items() if n.startswith(kind) and w in n) for k, (_, _, kind, ws) in enumerate(PANELS) for w in ws.split()}; g = grab(set(pick.values()) | {('rec', 2600)}); t = np.array(g['rec', 2600]); bl = t[100, 2]; BG = tuple(map(int, bl))
    logo = t[:88]; rows = np.where((logo != bl).any((1, 2)))[0]; logo = Image.fromarray(logo[rows[0]:rows[-1] + 1])
    for k, (fn, head, kind, ws) in enumerate(PANELS):
        S = Image.new('RGB', (1080, 1440), BG); d = ImageDraw.Draw(S); l = logo.resize((logo.width * 2, logo.height * 2), 0); S.paste(l, (18, 12))
        words(S, 'HX-1', 1080 - 18 - 15 * 14, 26, YE, 14); words(S, 'DICK SMITH VZ300', 1080 - 18 - 63 * 4, 116, GR, 4); d.rectangle([18, 158, 1061, 161], fill=YE); words(S, head, 18, 172, YE, 5 if len(head) < 53 else 4)
        for n, w in enumerate(ws.split()): x, y = 18 + n % 2 * 532, 212 + n // 2 * 408; S.paste(g[pick[k, w]].resize((512, 384), 0), (x, y)); d.rectangle([x - 2, y - 2, x + 513, y + 385], outline=GR, width=2)
        S.save(O + 'panel_%s.png' % fn, optimize=True); print(fn, S.size)
CLIPS = [('rec', 820, 1030), ('rec', 1470, 1620), ('rec', 1880, 1965), ('rec', 2085, 2260), ('rec', 9440, 9540), ('rec', 9760, 9850), ('f0', 850, 1000), ('f2', 1580, 1720), ('f3', 1560, 1660), ('f4', 3700, 3770), ('f5', 60, 130), ('f5', 1400, 1480), ('f6', 800, 920), ('f6', 1670, 1730), ('f7', 620, 740), ('f8', 790, 880), ('f8', 2560, 2640), ('f2', 4170, 4240), ('f9', 1900, 1990), ('f10', 7310, 7390), ('f10', 8100, 8180), ('c4', 190, 260)]
def gif(step=4, wide=512):
    want = [(f, k) for f, a, b in CLIPS for k in range(a, b, step)]; g = grab(set(want)); cols = []; out = []; t = []
    for m in want:
        im = g[m]; cols += [c for _, c in im.getcolors(256) if c not in cols]
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += step * 20
        else: out.append(im); t.append(step * 20)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768]); fr = [i.quantize(palette=pal, dither=0).resize((wide, wide * 3 // 4), 0) for i in out]
    fr[0].save(O + 'showcase.gif', save_all=True, append_images=fr[1:], duration=t, loop=0, optimize=False, disposal=1); print('showcase.gif', len(fr), 'pictures', sum(t) / 1000, 's', len(cols), 'colours', os.path.getsize(O + 'showcase.gif') / 1e6, 'MB')
def video(first, end, out='video/REDBACK-HX1.mp4', bits=12000000, scale=4, src='rec', fade=100):
    """from field first to end, exactly 50 fields a second (a VZ: 50.18), the last two seconds fading, sound too"""
    r = wave.open(P + src + '.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float)[::r.getnchannels()]; n = sum(1 for _ in fields(src, range(10 ** 5))); m = (end - first) * 960; R = r.getframerate(); print('%.2f fields a second recorded' % (n * R / len(x)))      # (sound and picture begin together: counted, not reckoned)
    y = np.interp((np.arange(m) / 960 + first) * len(x) / n, np.arange(len(x)), x); y -= y[0]; k = np.exp(-2 * np.pi * 6 / 48000); z = np.empty_like(y); a = p = 0.      # what a loudspeaker does anyway: a level that stands still is silence
    for i, v in enumerate(y.tolist()): a = k * (a + v - p); p = v; z[i] = a
    z *= 20000 / abs(z).max(); z[-fade * 960:] *= np.linspace(1, 0, fade * 960); o = wave.open(P + src + '48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(z.astype(np.int16), 2).tobytes()); o.close()
    w, h = next(fields(src, [0], False))[1].size; Image.new('RGB', (w * scale, h * scale)).save(P + src + '_plate.png'); open(P + src + '_plan.txt', 'w').write('%s%s.vid|%d|%d|%s_plate.png|10|%d\n' % (P, src, first, end - first, P + src, fade))
    s = open('../FoxForce5_VZ300/tools/video.cs').read(); assert '2200000' in s; open(P + src + '_video.cs', 'w').write(s.replace('2200000', str(bits)))
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\promo\\' + src + '_video.exe', '-r:System.Drawing.dll', 'build\\promo\\' + src + '_video.cs'], check=True)
    subprocess.run(['build\\promo\\' + src + '_video.exe', P + src + '_plan.txt', P + src + '48.wav', out], check=True, stdout=subprocess.DEVNULL); print(out, (end - first) / 50, 's', w * scale, h * scale, os.path.getsize(out) / 1e6, 'MB')
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[2:]; {'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'panels': panels, 'gif': gif, 'video': lambda: video(int(a[0]), int(a[1]), bits=int(a[2]) if a[2:] else 12000000)}[sys.argv[1]]()
