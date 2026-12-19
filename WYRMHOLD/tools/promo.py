"""py tools/promo.py rec      record a full play-through (the 'items' route) and the attract loop in vzemu, picture and sound
py tools/promo.py pics     gameplay and attract stills -> promo/
py tools/promo.py gif      the showcase GIF -> promo/WYRMHOLD-showcase.gif
py tools/promo.py mp4      the play-through -> promo/WYRMHOLD-playthrough.mp4 (and the attract -> promo/WYRMHOLD-attract.mp4)
py tools/promo.py zip      release/WYRMHOLD-sd.zip (the folder for the card, with the DOS attributes VZDOS needs)
The recordings are VZonPC's lossless field-by-field format; tools/video.cs (V-Max's, as in the silly season demo) encodes them."""
import os, sys, subprocess, wave, zipfile, zlib, struct
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, '..')
os.chdir(GAME)
sys.path.insert(0, HERE)
import walk

VZEMU = walk.VZEMU
OUT = 'promo'
B = 'build/promo'


# (name, field) in the recordings: chosen from build/promo/sheet_*.png
PLAY_SHOTS = [('road', 1440), ('wolf', 1580), ('skeleton', 2440), ('gate', 2760), ('crusher', 3080), ('armoury', 3360),
              ('goblin', 3680), ('mimic', 3960), ('knight', 4320), ('fountain', 4680), ('princess', 5000), ('barrier', 5440),
              ('bridge', 5840), ('gargoyle', 6240), ('wyrm-asleep', 6560), ('wyrm-eye', 6960), ('sunstone', 7120),
              ('the-end', 7680)]
ATTRACT_SHOTS = [('title', 900), ('the-tale', 1320), ('how-to-play', 2640), ('controls', 3240), ('treasures-sword', 4080),
                 ('treasures-ruby', 4380), ('three-lives', 4980), ('credits', 5700), ('credits-2', 6240)]
GIF = [('attract', 500, 260), ('play', 1560, 220), ('play', 2400, 120), ('play', 2700, 120), ('play', 3280, 140),
       ('play', 3660, 100), ('play', 3960, 100), ('play', 4300, 120), ('play', 4960, 100), ('play', 5400, 100),
       ('play', 5840, 120), ('play', 6200, 120), ('play', 6900, 140), ('play', 7080, 120), ('play', 7640, 120)]
SKIP = dict(play=40, attract=340)       # from the loading page / the title on


def load(fn):
    """a vzemu video: (fields as palette indices, palette)"""
    b = zlib.decompress(open(fn, 'rb').read(), -15); w, h = struct.unpack('<hh', b[6:10]); p = 10
    pal = np.zeros((256, 3), np.uint8); fr = []; last = None
    while p < len(b) and b[p] != 255:
        if b[p] == 2: pal[b[p + 1]] = list(b[p + 2:p + 5]); p += 5
        elif b[p] == 1: last = np.frombuffer(b, np.uint8, w * h, p + 1).reshape(h, w); fr.append(last); p += 1 + w * h
        else: fr.append(last); p += 1
    return fr, pal


def record(name, route):
    path, checks, t = walk.script(name, route)
    L = open(path).read().splitlines()
    i = next(k for k, l in enumerate(L) if l.startswith('vz '))
    L[i + 1:i + 1] = ['video %s/%s.vid' % (B, name), 'wav %s/%s.wav' % (B, name)]
    j = max(k for k, l in enumerate(L) if l.startswith('frames 50'))
    L[j + 1:j + 1] = ['videoend', 'wavend']
    open(path, 'w').write('\n'.join(L) + '\n')
    out = subprocess.run([VZEMU, path], cwd=GAME, capture_output=True, text=True).stdout
    open('%s/%s.log' % (B, name), 'w').write(out)
    print(name, out.strip().splitlines()[-1])


def marks(name):
    """field number of each clip start in a recording, from the clip numbers vzemu saw (the log's peeks are too sparse):
    found instead by replaying the route's script with 'print' of the frame at each untilmem"""
    return None


def rgb(fr, pal, k, scale=1):
    im = Image.fromarray(pal[fr[k]])
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im


def crop(fr):
    """the picture area inside vzemu's border"""
    a = np.array(fr)
    return a


def main():
    os.makedirs(B, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1:] or ['rec', 'pics', 'gif', 'mp4', 'zip']
    if 'rec' in what:
        walk.LATE = 10                 # about 0.4 s into each window
        route = walk.ROUTES['items'][0].replace('TITLE:F@5 ', 'TITLE~2:F@60 PROLOGUE PROLOGUE2 ')
        record('play', route)
        walk.LATE = 0
        record('attract', walk.ROUTES['attract'][0])
    if 'pics' in what:
        for vid, shots in (('play', PLAY_SHOTS), ('attract', ATTRACT_SHOTS)):
            fr, pal = load('%s/%s.vid' % (B, vid))
            for k, (name, f) in enumerate(shots):
                rgb(fr, pal, f, 4).save('%s/%s-%02d-%s.png' % (OUT, 'gameplay' if vid == 'play' else 'attract', k + 1, name))
        print('stills:', len(PLAY_SHOTS) + len(ATTRACT_SHOTS))
    if 'gif' in what:
        frames = []
        recs = {}
        for vid, f0, n in GIF:
            if vid not in recs:
                recs[vid] = load('%s/%s.vid' % (B, vid))
            fr, pal = recs[vid]
            for f in range(f0, f0 + n, 2):                  # 25 frames a second: one field in two
                frames.append(rgb(fr, pal, f, 2))
        pal_im = frames[0].quantize(8)
        q = [im.quantize(palette=pal_im, dither=Image.NONE) for im in frames]
        q[0].save('%s/WYRMHOLD-showcase.gif' % OUT, save_all=True, append_images=q[1:], duration=40, loop=0, optimize=True)
        print('gif: %d frames, %.1f MB' % (len(q), os.path.getsize('%s/WYRMHOLD-showcase.gif' % OUT) / 1e6))
    if 'mp4' in what:
        exe = os.path.abspath('build/video.exe')
        if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime('tools/video.cs'):
            subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+',
                            r'-out:build\video.exe', '-r:System.Drawing.dll', r'tools\video.cs'], check=True)
        Image.new('RGB', (960, 720)).save('%s/plate.png' % B)
        for vid, out in (('play', 'WYRMHOLD-playthrough'), ('attract', 'WYRMHOLD-attract')):
            fr, pal = load('%s/%s.vid' % (B, vid))
            first = SKIP[vid]                                # from the loading page on, not the emulator's own start
            r = wave.open('%s/%s.wav' % (B, vid)); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float)
            x -= x.mean()
            per = len(x) / float(len(fr))                    # samples a field
            x = x[int(first * per):]
            n = (len(fr) - first) * 960                       # the video runs at exactly 50 fields a second (48 kHz)
            y = np.interp(np.arange(n) * len(x) / n, np.arange(len(x)), x); y *= 26000 / max(1.0, np.abs(y).max())
            v = wave.open('%s/%s48.wav' % (B, vid), 'wb'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(48000)
            v.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); v.close()
            open('%s/plan.txt' % B, 'w').write('%s/%s.vid|%d|%d|%s/plate.png|25|50\n' % (B, vid, first, len(fr) - first, B))
            subprocess.run([exe, '%s/plan.txt' % B, '%s/%s48.wav' % (B, vid), '%s/%s.mp4' % (OUT, out)], check=True)
            print('%s.mp4 %.1f MB, %.0f s' % (out, os.path.getsize('%s/%s.mp4' % (OUT, out)) / 1e6, (len(fr) - first) / 50.0))
    if 'zip' in what:
        def put(z, src, name):
            i = zipfile.ZipInfo(name, (2026, 12, 19, 12, 0, 0)); i.create_system = 0; i.external_attr = 0x20
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, open(src, 'rb').read())
        with zipfile.ZipFile('release/WYRMHOLD-sd.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            d = zipfile.ZipInfo('WYRMHOLD/', (2026, 12, 19, 12, 0, 0)); d.create_system = 0; d.external_attr = 0x10; z.writestr(d, b'')
            for f in ('WYRMHOLD.VZ', 'WYRMHLD1.DAT'):
                put(z, 'release/' + f, 'WYRMHOLD/' + f)
            put(z, 'promo/README.txt', 'WYRMHOLD/README.TXT')
        print('release/WYRMHOLD-sd.zip %.1f MB' % (os.path.getsize('release/WYRMHOLD-sd.zip') / 1e6))


if __name__ == '__main__':
    main()
