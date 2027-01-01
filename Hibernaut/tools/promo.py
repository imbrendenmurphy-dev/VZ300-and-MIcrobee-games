"""The pictures and the film for publishing: showcase/ and video/, out of recordings in build/promo.
py tools/promo.py index NAME [step] [first] [last] | stills | panels | gif | video FIRST END        (moments picked below are fields of those recordings: look again after filming anew)
The recordings are made by tests/promo.py (poses: a copy of build/video_new/rec.vid, from tools/clips_video.py new)"""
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
STILLS = {'attract_01_the_ark': ('rec', 640), 'attract_02_ten_thousand_people': ('rec', 980), 'attract_03_twelve_wake_up': ('rec', 1350), 'attract_04_out_of_the_ice': ('rec', 1500), 'attract_05_among_the_trees': ('rec', 1650), 'attract_06_light_a_hearth': ('rec', 2190),
          'attract_07_what_was_frozen_wakes': ('rec', 2400), 'attract_08_the_shoal': ('rec', 2550), 'attract_09_the_name_falls': ('rec', 2850), 'attract_10_title_cold': ('rec', 3340), 'attract_11_title': ('rec', 3780), 'attract_12_title_fly_by': ('rec', 3930),
          'attract_13_a_warden': ('rec', 5640), 'attract_14_you_are_number_twelve': ('rec', 5920), 'attract_15_a_region_thaws': ('rec', 6380), 'attract_16_why_your_suit': ('rec', 6690), 'attract_17_not_all_that_sleeps': ('rec', 6830), 'attract_18_somebody_lit_a_fire': ('rec', 7150),
          'attract_19_curl_up': ('rec', 9110), 'attract_20_swim': ('rec', 9560), 'attract_21_ten_tools': ('rec', 9700), 'attract_22_six_guardians': ('rec', 9990), 'attract_23_the_keys': ('rec', 10650), 'attract_24_go_and_light_it': ('rec', 10890),
          'game_01_the_stacks': ('cold', 110), 'game_02_a_window_in_the_hull': ('q0', 560), 'game_03_a_spark_on_a_cracked_wall': ('curl', 84), 'game_04_shoot_the_hearth': ('q0', 1700), 'game_05_it_thaws': ('q0', 1925), 'game_06_up_a_vine': ('q1', 215),
          'game_07_the_orchard_cold': ('q1', 4980), 'game_08_the_orchard_warm': ('q4', 8250), 'game_09_glass_trees': ('q1', 5200), 'game_10_the_orchard_awake': ('run', 125), 'game_11_in_the_branches': ('run', 192), 'game_12_the_well_frozen': ('q2', 4000),
          'game_13_swimming': ('swim', 110), 'game_14_the_shoal_in_the_ice': ('q2', 2000), 'game_15_the_foundry': ('q2', 5000), 'game_16_the_line': ('line', 84), 'game_17_the_foundry_cold': ('q2', 13000), 'game_18_the_foundry_warm': ('q2', 13250),
          'game_19_the_great_wheel': ('q3', 900), 'game_20_the_choir': ('q2', 12000), 'game_21_the_arc': ('q2', 8500), 'game_22_the_choir_awake': ('q4', 1250), 'game_23_the_sleepers': ('q2', 9250), 'game_24_number_ten': ('q2', 9500),
          'game_25_the_hull': ('q4', 5000), 'game_26_a_world_very_near': ('q4', 4500), 'game_27_the_heart': ('q5', 2100), 'game_28_the_race_back': ('q5', 3300), 'game_29_warm_hands': ('poses', 1700), 'game_30_the_whole_ark': ('pages', 320), 'game_31_what_12_carries': ('pages', 1330), 'game_32_the_fins': ('pages', 1180),
          'guardian_01_old_mother': ('f0', 1030), 'guardian_02_the_gardener': ('f1', 2620), 'guardian_03_the_shoal': ('f2', 2000), 'guardian_04_the_smelt': ('f3', 1840), 'guardian_05_the_cantor': ('f4', 2700), 'guardian_06_eleven': ('f5', 1300), 'guardian_07_old_mother_hit': ('f0', 700), 'guardian_08_calming_eleven': ('c5', 1440)}
KINDS = ('attract', 'game', 'guardian')
# ---------------------------------------------------------------- upright panels for Facebook, 1080 x 1350 (4:5): the game's own name, letters and colours, cold or warm; six pictures at exactly two times
WARM, COLD = [(76, 58, 180), (193, 229, 0), (48, 210, 0), ('rec', 3930)], [(200, 78, 240), (191, 200, 173), (65, 175, 113), ('rec', 3340)]      # ground, letters, lines, where the name is taken from
PANELS = [('1_attract', WARM, 'FILM STRAIGHT OFF THE SD CARD', 'attract_01 attract_02 attract_04 attract_06 attract_08 attract_11'), ('2_story', COLD, 'SOMEBODY LIT A FIRE BEFORE YOU WOKE', 'attract_13 attract_14 attract_16 attract_15 attract_17 attract_18'),
          ('3_frozen', COLD, 'A WORLDSHIP, FROZEN SOLID', 'game_02 game_09 game_12 game_15 game_20 game_23'), ('4_thaw', WARM, 'LIGHT A HEARTH AND THE WHOLE REGION THAWS', 'game_04 game_05 game_07 game_08 game_17 game_18'),
          ('5_awake', WARM, 'EVERYTHING HAS BEEN WAITING TO GROW', 'game_10 game_11 game_06 game_19 game_22 game_28'), ('6_powers', COLD, 'TEN POWERS, FROM THE ELEVEN BEFORE YOU', 'game_03 game_21 game_16 game_13 game_32 game_24'),
          ('7_guardians', WARM, 'SIX GUARDIANS: FIGHT THEM, OR CALM THEM', 'guardian_01 guardian_02 guardian_03 guardian_04 guardian_05 guardian_06')]
def words(im, t, x, y, c, z):
    sys.path.insert(0, 'tools'); from cinema import _f; d = ImageDraw.Draw(im)
    for i, ch in enumerate(t):
        for r, q in enumerate(_f[ch]):
            for k in range(3):
                if int(q) >> (2 - k) & 1: d.rectangle([x + (4 * i + k) * z, y + r * z, x + (4 * i + k + 1) * z - 1, y + (r + 1) * z - 1], fill=c)
def panels():
    [os.remove(f) for f in glob.glob(O + 'panel_*.png')]; pick = {w: next(m for n, m in STILLS.items() if n.startswith(w)) for p in PANELS for w in p[3].split()}; g = grab(set(pick.values()) | {WARM[3], COLD[3]})
    for fn, (bg, ink, line, at), head, ws in PANELS:
        t = np.array(g[at])[6:60 if at == WARM[3] else 68]; ok = np.zeros(t.shape[:2], bool)
        for c in ((193, 229, 0), (154, 50, 54), (156, 51, 50)) if at == WARM[3] else ((191, 200, 173), (65, 175, 113)): ok |= (abs(t.astype(int) - c).sum(2) < 12)
        r = np.where(ok.sum(1) > 3)[0]; gap = np.where(np.diff(r) > 3)[0]; r = r[:gap[0] + 1] if len(gap) else r; q = np.where(ok[r[0]:r[-1] + 1].sum(0) > 8)[0]; logo = np.where(ok[..., None], t, np.array(bg, np.uint8))[r[0]:r[-1] + 1, q[0]:q[-1] + 1].astype(np.uint8)
        S = Image.new('RGB', (1080, 1350), bg); d = ImageDraw.Draw(S); l = Image.fromarray(logo); S.paste(l.resize((l.width * 2, l.height * 2), 0), (20, 10)); words(S, 'DICK SMITH VZ300', 1080 - 20 - 63 * 6, 20, ink, 6); words(S, '128K SD CARD', 1080 - 20 - 47 * 4, 62, line if at == WARM[3] else ink, 4)
        y0 = 112 if at == WARM[3] else 112; z = 5; d.rectangle([20, y0, 1059, y0 + 3], fill=ink); words(S, head, 20, y0 + 13, ink, z)
        for n, w in enumerate(ws.split()): x, y = 20 + n % 2 * 528, 160 + n // 2 * 397; S.paste(g[pick[w]].resize((512, 384), 0), (x, y)); d.rectangle([x - 2, y - 2, x + 513, y + 385], outline=line, width=2)
        S.save(O + 'panel_%s.png' % fn, optimize=True); print(fn, S.size, l.size)
CLIPS = [('rec', 3750, 3850), ('rec', 560, 660), ('rec', 1420, 1530), ('rec', 2140, 2200), ('cold', 30, 200), ('curl', 20, 110), ('hearth', 70, 290), ('run', 30, 194), ('f0', 690, 800), ('swim', 60, 190), ('f1', 2580, 2660), ('line', 24, 200), ('f2', 1960, 2100), ('q2', 8440, 8530), ('f3', 1790, 1880), ('q3', 870, 960), ('f4', 2660, 2740), ('q4', 4440, 4540), ('f5', 1230, 1350), ('q5', 3100, 3330)]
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
def video(first, end, out='video/HIBERNAUT-youtube.mp4', bits=12000000, scale=4, src='rec', fade=100):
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
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[2:]; {'index': lambda: index(a[0], *map(int, a[1:])), 'stills': stills, 'panels': panels, 'gif': gif, 'video': lambda: video(int(a[0]), int(a[1]), bits=int(a[2]) if a[2:] else 12000000)}[sys.argv[1]]()
