"""The pictures and the film for publishing: showcase/ and video/, out of recordings in build/promo (py tests/promo.py attract; py tests/promo.py game expert 0 71, expert 1 71, expert 2 71).
py tools/promo.py index NAME [step] [first] [last] | stills | panels | gif | video FIRST END [BITS]        (the moments picked below are fields of those recordings: look again after filming anew)"""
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
STILLS = {'attract_%02d_%s' % (n + 1, k): ('rec', f) for n, (k, f) in enumerate([('loading', 450), ('a_ball_waits', 675), ('through_the_tube', 825), ('title', 1108), ('letters_kicked_about', 1350), ('over_the_chequers', 1800), ('title_in_the_tunnel', 2100), ('the_mine', 2775), ('ride_the_cart', 3000), ('three_bumpers', 3300), ('blast_the_shaft_open', 3430), ('red_planet', 3560),
          ('wells_that_pull', 3750), ('hit_the_saucer', 3975), ('reach_the_launch_pad', 4200), ('blizzard', 4350), ('loop_the_loop', 4575), ('break_the_ice', 4725), ('hit_the_tower', 4950), ('how_to_play', 5175), ('best_scores_mine', 5475), ('best_scores_red_planet', 5925), ('best_scores_blizzard', 6225), ('the_computer_plays', 6600)])}
STILLS.update({'game_%02d_%s' % (n + 1, k): (f, t) for n, (k, f, t) in enumerate([(k, 'expert%d_71' % i, t) for i, k, t in [(0, 'choosing_a_table', 90), (0, 'mine_plunger', 15233), (0, 'mine_flippers', 2160), (0, 'mine_wheel_and_bumpers', 1630), (0, 'mine_on_the_cart', 1612), (0, 'mine_targets', 3326), (0, 'mine_into_the_shaft', 6468), (0, 'mine_down_the_shaft', 6550), (0, 'mine_dynamite', 7732), (0, 'mine_blasting_all_x_3', 5310), (0, 'mine_jackpot', 15161),
          (1, 'mars_plunger', 630), (1, 'mars_wells', 5482), (1, 'mars_saucer_hit', 1890), (1, 'mars_upper_flipper', 2475), (1, 'mars_crater', 5805), (1, 'mars_wormhole', 6537), (1, 'mars_zero_gravity', 5930), (1, 'mars_floating_all_x_3', 6165), (1, 'mars_launch_pad', 7109), (1, 'mars_the_table_takes_off', 7325),
          (2, 'bliz_plunger', 585), (2, 'bliz_flippers', 2295), (2, 'bliz_loop', 2430), (2, 'bliz_whirlwind', 3240), (2, 'bliz_warm_all_x_3', 1080), (2, 'bliz_the_ice_is_broken', 2970), (2, 'bliz_the_tower', 3015), (2, 'bliz_hit_the_tower', 4297), (2, 'bliz_avalanche', 4450), (2, 'bliz_jackpot', 4575), (0, 'new_high_score', 19860)]])})
KINDS = ('attract', 'game')
# ---------------------------------------------------------------- upright panels for sharing, 1080 x 1350 (4:5): the game's own name, letters and colours; six pictures at exactly two times, untouched
BLUE, SNOW = [(76, 58, 180), (193, 229, 0), (48, 210, 0), (154, 50, 54)], [(200, 78, 240), (191, 200, 173), (65, 175, 113), (212, 127, 0)]      # ground, letters, lines, the lower half of the name
PANELS = [('1_attract', BLUE, 'A SHOW STRAIGHT OFF THE SD CARD', 'attract_03 attract_04 attract_06 attract_07 attract_05 attract_02'), ('2_tables', BLUE, 'THREE TABLES. PICK ONE', 'attract_08 attract_24 attract_12 game_12 attract_16 game_22'),
          ('3_mine', BLUE, 'THE MINE. BLAST IT OPEN', 'game_04 game_05 game_06 game_07 game_03 game_10'), ('4_red_planet', BLUE, 'RED PLANET. HALF THE GRAVITY', 'game_13 game_14 game_15 game_16 game_19 game_20'),
          ('5_blizzard', SNOW, 'BLIZZARD. MIND THE WIND', 'game_24 game_23 game_29 game_28 game_26 game_30'), ('6_caught', BLUE, 'CAUGHT. DOWN YOU GO', 'game_08 game_09 game_17 game_18 game_25 game_27'),
          ('7_jackpot', SNOW, 'JACKPOT. AND AGAIN FOR MORE', 'game_11 game_31 game_21 game_32 attract_21 attract_23')]
def words(im, t, x, y, c, z, right=False):
    """the letters of the scores, z x 1.5z to a dot as on the VZ"""
    from scorefont import F; d = ImageDraw.Draw(im); w = 2 * z; h = 3 * z; x -= len(t) * 8 * w if right else w
    for i, ch in enumerate(t):
        for r, q in enumerate(F[ch]):
            for k, b in enumerate(q):
                if b == '#': d.rectangle([x + (8 * i + k + 1) * w, y + r * h, x + (8 * i + k + 2) * w - 1, y + (r + 1) * h - 1], fill=c)
def panels():
    sys.path.insert(0, 'tools'); import lettering as L
    [os.remove(f) for f in glob.glob(O + 'panel_*.png')]; pick = {w: next(m for n, m in STILLS.items() if n.startswith(w)) for p in PANELS for w in p[3].split()}; g = grab(set(pick.values()))
    for fn, (bg, ink, line, low), head, ws in PANELS:
        S = Image.new('RGB', (1080, 1350), bg); d = ImageDraw.Draw(S); a = np.full((56, 128), 2); L.chrome(a, 'UPSHOT', 62, 17, 2.9, 3.4, 8.6, 2.5, slant=.13, lift=lambda k: k * 1.7)
        ys, xs = np.where(a != 2); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; l = Image.fromarray(np.array([line, ink, bg, low], np.uint8)[a]); S.paste(l.resize((l.width * 2, l.height * 3), 0), (20, 6)); assert 6 + l.height * 3 <= 108, l.size
        words(S, 'VZ200 AND VZ300', 1060, 22, ink, 2, True); words(S, '128K SD CARD', 1060, 70, line if bg == BLUE[0] else ink, 1, True); d.rectangle([20, 110, 1059, 113], fill=ink); assert len(head) * 32 <= 1048, head; words(S, head, 20, 119, ink, 2)
        for n, w in enumerate(ws.split()): x, y = 20 + n % 2 * 528, 160 + n // 2 * 397; S.paste(g[pick[w]].resize((512, 384), 0), (x, y)); d.rectangle([x - 2, y - 2, x + 513, y + 385], outline=line, width=2)
        S.save(O + 'panel_%s.png' % fn, optimize=True); print(fn, S.size)
CLIPS = [('rec', 760, 860), ('rec', 1000, 1220), ('rec', 1960, 2060), ('expert0_71', 15197, 15245), ('expert0_71', 1540, 1690), ('expert0_71', 3290, 3340), ('expert0_71', 6450, 6490), ('expert0_71', 6514, 6640), ('expert0_71', 5290, 5400), ('expert1_71', 608, 720), ('expert1_71', 5460, 5560), ('expert1_71', 5800, 5960), ('expert1_71', 7085, 7150), ('expert1_71', 7205, 7420),
         ('expert2_71', 560, 700), ('expert2_71', 1060, 1190), ('expert2_71', 2410, 2490), ('expert2_71', 2930, 3070), ('expert2_71', 4225, 4300), ('expert2_71', 4375, 4600)]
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
def video(first, end, out='video/UPSHOT-attract.mp4', bits=12000000, scale=4, src='rec', fade=100):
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
