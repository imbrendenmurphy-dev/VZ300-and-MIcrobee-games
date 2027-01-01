#!/usr/bin/env python3
"""py build.py    builds TORWAKE.VZ and TORWAKE.DAT into release/.  (The land is painted again only if tools/paint.py changed.)

TORWAKE.DAT, in units of 2K:   0 a sector of magic and boot.asm   2 the engine   7 a test pattern   8 the game and its drawings   16 the overlays, 6K each: the title, the land, the five dungeons
37 everybody's places, and with those of the Crown Age and the Gone their drawings and words   40 the scraps   43 the three saved games, two copies each (src/save.asm)   45 what is solid: a sector for each 512 x 128 dots, in the order of the land below   91 what is said, five to a sector   99 the views from the lookouts, then the films of the giant (tools/giant.py)
then the land in the Green and Grey Ages, the sheet of rooms (tools/rooms.py) in each, the five dungeons (tools/dungeon.py) two to a sheet, the land in the Crown Age and the Gone, and what is indoors in each: row by row, 1K for each piece: 64 x 32 dots, then the same two dots further along
last, the pieces that take the place of others when something has been done in an earlier age, or by lamplight (build/extra.npz; VARIANTS in src/tools.asm), and what is solid then"""
import os, sys, subprocess, zlib, math, random
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip, reel, cine, sprites as S, music as M, tunes as TU, dungeon as U, giant as GI
from PIL import Image
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, DATAU, NDATA, OVERU, PEOPLEU, SCRAPU, SAVEU, SOLIDU, TEXTU, FILMU = 2, 4, 7, 8, 8, 16, 43, 46, 49, 51, 97, 105; OVL = 0xD000; SAVEV = 3
C = dict(G=0, Y=1, B=2, R=3); ENTS, INENTS = 84, 18; ENTS2 = 60; assert ENTS % 12 == ENTS2 % 12 == INENTS % 6 == 0; AGEX = 0xF000 + 10 * (ENTS2 + INENTS)
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302""".split()))
FOLKS = dict(baker='MY LOAVES JUMPED OFF THE SHELF|LAST NIGHT. THE GROUND DID|IT, NOT ME.', elder='YOUR MASTER DREW THE BENT TREE|IN THE OLD WOOD, AND WOULD|NEVER SAY WHY.', child='THE HILL SNORES! I HEARD IT.|PUT YOUR EAR TO THE GROUND.|NOBODY BELIEVES ME.',
             farmer='MY TURNIPS ALL LEAN EAST THIS|YEAR, AS IF SOMETHING THERE|WERE BREATHING IN.', digger='CRACKED STONE WANTS IRON. THEY|SANK A GOOD BLADE IN THE MARSH|BEFORE THE WATER ROSE.', weaver='THE TUNNEL IN THE OLD WOOD|FELL IN. MY GRANDCHILDREN WILL|HAVE TO DIG IT OUT.',
             fisher='YOU CROSSED THE RIVER? THEN|YOU WALKED WHERE MY NETS HANG,|OR WHERE THEY HUNG.', eyes='TWO EYES, BOTH SHUT. I SAW|THEM FROM THE TALL TOWER. I|HAVE NOT SLEPT SINCE.', shepherd='THE STANDING STONES HUM WHEN|THE GROUND SHAKES. LOOK IN|THE MIDDLE OF THE RING.',
             ear='RING A BELL IN ITS EAR, SAID|MY MOTHER, AND IT WILL NOD|BEFORE YOU EVEN REACH IT.', hermit='A GLASS TURNS INDOORS TOO.|WALLS FALL. WATER DRIES. TRY|IT WHERE THE WAY IS SHUT.', child2='I WAS SMALL WHEN IT WOKE. I|TOLD THEM THAT IT SNORED.|NOBODY BELIEVED ME.',
             honey2='WE LIVE ON HONEY AND RAIN.|THE BEES DO NOT MIND ASH.', map2='THE LAST MAPMAKER HID THREE|THINGS, SO THAT IT COULD BE|PUT BACK TO SLEEP.', eyes2='IT LOOKS AT YOU. IT ALWAYS|LOOKS AT YOU. STRIKE WHILE|THE EYES ARE OPEN.')
FOLKS.update(baker4='THE KING EATS FORTY LOAVES A|DAY. HE THROWS THEM DOWN THE|STAIRS, FOR WHAT KNOCKS.', elder4='THE KING ASKED ME FOR MAPS OF|THE HILL. I DREW HIM RIVERS.|IT IS SAFER.', farmer4='I PLOUGHED UP A TOOTH, AS TALL|AS MY DAUGHTER. WE PUT IT|BACK, AND SAID NOTHING.', weaver4='THEY LEFT THE CAVES DARK. TAKE|A LAMP. SOMEBODY PAINTED IN|THERE, FOR WHO BRINGS LIGHT.',
             fisher4='THE BRIDGE COST ME MY TRADE.|IT IS A GOOD BRIDGE. MIND THE|TOLL MAN.', monk='WE PRAY THAT IT SLEEPS. THE|KING PRAYS THAT IT IS A HILL.|ONE OF US IS HEARD.', shepherd4='FOUR ROUND ROCKS, HOLLOW IN|THE MIDDLE. SHEEP FALL IN. I|WANT A TREE, OR A ROPE.', widow='HE WENT DOWN THE MINE WITH A|LAMP. ONLY THE LAMP CAME|UP AGAIN.', hermit4='MY MASTER HAD A MASTER, AND HE|HAD ACORNS. AN OAK IS A LADDER|IF YOU CAN WAIT.',
             inn='TWELVE PAGES, HE SAID. HE PAID|FOR HIS BED WITH A DRAWING OF|IT, AND LOST THE REST.', smith='THEY WANT CHAINS, SAYS THE|KING. HOW LONG? I ASKED. HE|LOOKED OUT AT THE HILL.', scribe='I WRITE DOWN EVERY TREMOR.|THEY COME FASTER WHEN HE|DIGS. NOBODY READS ME.', child5='IN THE BIG HOLE THERE IS AN|ECHO, BUT IT ANSWERS BEFORE|YOU SHOUT.', digger5='WE DUG FOR ITS BED. THERE IS|NOTHING UNDER IT. IT WAS THE|FLOOR.',
             fisher5='FROM THE LAST TOWER, SOUTH TO|THE SHORE: TWO POSTS. THROW A|ROPE, AND STAND ON ITS HEAD.', widow5='NOW THAT IT HAS GONE I CANNOT|SLEEP. IT IS TOO QUIET.', hermit5='HE CAME BACK ONCE. HE SAT DOWN|IN THE HOLLOW WHERE IT LAY,|AND SANG ALL NIGHT.')
LATER = dict(guard='THE KING BUILT HIS HALL ON THE|WARM HILL. THE FLOOR THUMPS.|HE SAYS IT IS DRUMS.', miner='WE DIG FOR RED GLASS. THE DEEP|SHAFT BREATHES. IN AND OUT, IN|AND OUT. NOBODY GOES NOW.', child4='THE OLD SONG PUTS THE HILL TO|SLEEP. MY GRAN KNEW ALL FIVE|PARTS. I KNOW NONE.', plough='CROWNS COME AND GO. TURNIPS|STILL LEAN EAST.', mason='WE CUT STONE FROM ITS BACK.|SOMETIMES THE QUARRY TWITCHES.|THEY PAY US DOUBLE.',
             left='ONE DAY IT GOT UP AND LEFT. IT|FORGOT A HAND. GO IN BETWEEN|THE FINGERS, IF YOU MUST.', child3='GRAN SAYS THERE WAS A HILL|HERE, AND THAT IT SNORED.|I DO NOT BELIEVE HER.', mapper='A MAPMAKER CAME TO ME, OLD.|HE SAID: NOBODY EVER ASKED|THE HILL WHAT IT WANTED.', gulls='SEE THE HEAD, FAR OUT IN THE|BAY? THE GULLS NEST ON IT.|IT DOES NOT SEEM TO MIND.', toll='A PENNY TO CROSS. NO PENNY?|THEN CROSS, AND SAY YOU|PAID.', cutter='THE KING WANTS EVERY OAK FOR|HIS ROOF. PLANT ONE FOR ME,|SOMEWHERE HE CANNOT SEE.', sentry='I GUARD THE WALL. FROM WHAT?|NOBODY SAID. IT FACES THE|HILL.', pilgrim='I WALKED A YEAR TO SEE ITS|FACE. IT WAS ASLEEP. SO I|WALKED ON.', carter='RED GLASS, UP TO THE CASTLE.|IT HUMS IN THE CART. THE OX|HUMS BACK.',
             digger3='EVERYONE COMES TO SEE WHERE IT|LAY. I SELL THEM STONES.|THEY ARE ONLY STONES.', wood3='THE TREES GO FIRST WHERE IT|USED TO DREAM. MIND THE|SHADES. THEY WERE DREAMS.', sailor='TWO POSTS, AND THE BAY IN|BETWEEN. MY FATHER HAD A ROPE.|I HAVE A FATHER WITH NO ROPE.', marsh3='THE WATER WENT WITH IT. SO DID|THE TOADS. I MISS THE TOADS.')
#        whose words; what they have; what it takes of the tools, the lullaby, what is planted; what they say to it.  0 acorns 1 the lamp 2 the rope 3 the whistle, 16 on a page
GIFTS = [('hermit', 0, 0, 0, 0, 'g_acorns'), ('miner', 1, 0, 0, 0, 'g_lamp'), ('fisher', 2, 0, 0, 0, 'g_rope'), ('eyes', 3, 0, 0, 0, 'g_whistle'), ('plough', 16 + 10, 0, 0, 15, 'g_plough'), ('child3', 16 + 11, 0, 31, 0, 'g_child')]
SAID = dict(g_acorns='FOUR ACORNS. I AM TOO OLD TO|WAIT FOR THEM. PUT THEM IN|SOFT EARTH, IN THE GREEN AGE.', g_lamp='MY LAMP. THE OLD CAVES ARE|DARK IN THIS AGE AND AFTER IT.|I AM NOT GOING IN AGAIN.', g_rope='TAKE MY ROPE. IT SPANS TWO|POSTS. AND STEP ASIDE FROM A|CHARGE: IT TRIPS WHAT PASSES.', g_whistle='IT IS A BONE WHISTLE. W, THEN|RETURN, UNDER THE SKY, AND A|BIRD COMES. NOT A SMALL ONE.', g_plough='FOUR OAKS, ALL OF THEM OLD!|WHO PLANTED THEM? HERE. THIS|LAY UNDER THE FIRST.', g_child='YOU SING, SOFTLY. SHE LISTENS.|GRAN HAD THIS IN HER BED. SHE|SAID: FOR WHOEVER KNOWS IT.',
            m_sprout='A LITTLE OAK. IT WANTS A|HUNDRED YEARS OR SO.', m_earth='A ROUND OF SOFT EARTH.|SOMETHING COULD GROW HERE.', m_planted='YOU PUT AN ACORN IN THE EARTH.|NOW IT ONLY NEEDS TIME, AND|YOU HAVE PLENTY.', m_posts='TWO POSTS FACE EACH OTHER.|IF YOU HAD A ROPE ...', m_bird='A BIRD, AS TALL AS YOU. IT|FLIES ONLY TO LOOKOUTS WHERE|YOU HAVE RESTED.',
            m_level1='FOUR PAGES! IN THE MARGIN: HOW|TO HOLD A SPADE BY ITS END.|YOU REACH FARTHER NOW.', m_level2='EIGHT PAGES! HE MARKED THE|WILD BEES. YOU FIND HONEY AT|EVERY LOOKOUT NOW.', m_level3='ALL TWELVE. THE BOOK IS WHOLE.|WHATEVER YOU BEAT LEAVES YOU|A HEART NOW.')
SAID.update(m_spring='YOU ROLL THE STONE ON TO THE|SPRING. THE STREAM WILL TAKE A|HUNDRED YEARS TO NOTICE.', m_spring2='THE STONE SITS TIGHT. UNDER IT|THE WATER LOOKS FOR ANOTHER|WAY.', m_shed='AN EMPTY HOUSE, SHUT UP AND|STUFFY. YOU OPEN THE DOOR, AND|LEAVE IT OPEN.', m_shed2='THE DOOR STANDS OPEN. NOBODY|HOME. NOT YET.', m_ruin='A FALLEN HOUSE. IT STOOD SHUT|FOR A HUNDRED YEARS, AND THE|DAMP HAD IT.', m_bees='BEES HAVE MOVED IN! THE WHOLE|HOUSE IS HONEY. YOU TAKE TWO|JARS OF IT.', m_bees2='THE BEES HUM. YOU HAVE ALL THE|JARS YOU CAN CARRY.',
            m_mark0='PAINT THAT LIVES ON LAMPLIGHT:|A ROUND STONE IN A SPRING, AND|FEET WHERE THE WATER RAN.', m_mark1='LAMPLIGHT PAINT: A LONE HOUSE,|ITS DOOR LEFT OPEN. BESIDE IT,|LATER ON, BEES.', m_glass2='LAMPLIGHT PAINT: A HAND ON THE|WALL. BESIDE IT AN HOURGLASS,|AND ITS SAND HAS RUN OUT.', m_hand='YOU PUT YOUR HAND ON HIS. IT|FITS. THE WALL WAS ONLY|PLASTER, AND IT GIVES WAY.', m_mark3='LAMPLIGHT PAINT: TWO EYES. HE|WROTE: I SANG, AND IT SMILED.|I NEVER TOLD THE KING.',
            m_tin='HIS TIN OF MOTH PAINT! A DAB|ON YOUR COLLAR: MOTHS SIT DOWN|ON YOU NOW, AND DO NOT BITE.', m_brooch='RED GLASS, LOST IN THE MUD: A|BROOCH. AFTER A BLOW YOU ARE|SAFE FOR TWICE AS LONG.')
FSPRING, FSHED, FNICHE = 20, 21, 22                                                     # (in the saved list of what is opened, after the chests)
PAGES = ['HIS SKETCHBOOK! A PAGE OF IT.|THE HILL FROM THE EAST. BELOW:|IT HAS EYELIDS.', 'A PAGE: AN OAK, DRAWN FOUR|TIMES, A CENTURY APART. HE|SIGNED ONLY THE LAST.', 'A PAGE: THE HILL IS GONE. HE|HAS DRAWN ITS OUTLINE ANYWAY,|AND SHADED IT WITH CARE.', 'A PAGE: AN EAR. AND BESIDE IT:|I SAID GOOD MORNING. THE|GROUND MOVED A LITTLE.', 'A PAGE: THE LAKE. HE SAT HERE|FOR A WEEK, IT SAYS, AND THE|FISH GOT USED TO HIM.', 'A PAGE, WET: ITS HEAD ABOVE|THE SEA. IT LOOKS PLEASED.|SO WE DID NOT HURT IT.',
         'A PAGE: MINERS. AND BELOW:|I DREW THEM THE WAY IN. THAT|WAS THE FIRST THING I DID.', 'A PAGE, IN THE DARK: ONLY THE|WORD SORRY, IN FOUR HANDS.|ALL FOUR ARE HIS.', 'A PAGE: FIVE LINES OF NOTES.|THE SONG. THE LAST LINE HE|CROSSED OUT, AND PUT BACK.', 'A PAGE: YOU, ASLEEP BY THE|FIRE, AND SMALL. HE DREW THE|HILL IN THE WINDOW.', 'A PAGE: FOUR OAKS, NOT YET|PLANTED. UNDER THEM: WREN|WILL SEE TO IT.', 'A PAGE: A QUESTION MARK, AS|BIG AS THE PAPER. AND TINY,|IN A CORNER: ASK IT.']
OVERS = ['title', 'land', 'ear', 'lung', 'heart', 'hand', 'dream', 'away', 'sound']
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
# icons: 7 dots wide, over two letters' places
ICONS = dict(G_HEART=".RR.RR. RRRRRRR RRRRRRR ..RRR.. ...R...", G_HOLLOW=".YY.YY. Y..Y..Y Y.....Y ..Y.Y.. ...Y...", G_SCRAP="YYYYYY. YRYYBY. YYRYYB. YBYRYYY YYYYYYY", G_GLASS="YYYYYYY .BRRRB. ..YRY.. .Y.R.Y. YYYYYYY", G_BLADE="....YY. ...YYY. B.YYY.. .RYY... RRB....", G_BELL="...Y... ..YYY.. ..YYY.. .YYYYY. ...R...", G_JAR=".RRR... ..Y.... .YYY... .YRY... .YYY...", G_KEY=".YY.... Y..YYYY Y..Y.Y. .YY..Y. .......")
def icon(s): return [[sum((2 if c in '.' else C[c]) << (6 - 2 * i) for i, c in enumerate((r + '.')[h:h + 4])) for r in s.split()] for h in (0, 4)]
def sound_file(words, pan):
    """the words of src/ov_sound.asm, and its notes"""
    st = lambda n: round(440 * 2 ** ((n - 69) / 12) * 65536 / (3546900 / 276)); rec = lambda n, *v: ' dw %s\n db %d\n' % (','.join('%d,%d' % (st(a) if a else 0, w) for a, w in v), n)
    V = [(64, 110), (48, 120), (72, 90), (55, 80)]; T = dict(t_where1='WHERE THE SOUND COMES OUT', t_o0='THE SPEAKER', t_o1='THE CASSETTE SOCKET', t_o2='BOTH', t_hint1='UP, DOWN: CHOOSE    FIRE: TEST', t_hint2='RETURN: KEEP IT, AND BACK',
             t_h0='TEST: THE SPEAKER', t_a0='THE VZ ITSELF SOUNDS.', t_b0='ITS CASSETTE SOCKET IS SILENT.', t_h1='TEST: THE CASSETTE SOCKET', t_a1='THE CASSETTE SOCKET SOUNDS.', t_b1='THE VZ ITSELF IS SILENT.', t_h2='TEST: BOTH', t_a2='THE VZ AND ITS CASSETTE', t_b2='SOCKET SOUND TOGETHER.',
             t_t0='TONES, LOW TO HIGH', t_t1='DRUM AND HISS', t_t2='A TUNE', t_t3='THE MUSIC WHILE YOU PLAY', t_t4='A FILM: SIX CHANNELS', t_hint3='FIRE: AGAIN     RETURN: BACK')
    assert all(len(v) <= 31 for v in T.values())
    with open('build/sound.inc', 'w') as f:
        f.writelines('%s: %s\n' % (k, words(v)) for k, v in T.items()); f.write('OUTS: dw t_o0,t_o1,t_o2\nTESTS: dw t_t0,t_t1,t_t2,t_t3,t_t4\nABOUT: dw %s\npan_dev2: %s\n' % (','.join('t_%s%d' % (c, i) for i in range(3) for c in 'hab'), pan(' SOUND')))
        one = lambda i: [v if i == j else (0, 0) for j, v in enumerate(V)]; f.write('CHORD:\n' + ''.join(rec(28, *one(i)) for i in (1, 3, 0, 2)) + rec(75, *V) + 'DRUM:\n' + rec(8, (45, 128), (45, 128), (0, 0), (0, 0)))
def words(s): return 'db ' + ',254,'.join(','.join(str(GL.index(c)) for c in l) if l else '10' for l in s.split('|')) + ',255'
def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w'))
    b = open('build/%s.bin' % out, 'rb').read(); t = open(src, encoding='utf8').read()
    if 'phase:' in t:                                                                   # something reserved before its size was known would shift all that follows
        sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % out) if len(l.split()) == 2}; o = int(t.split('org ')[1].split()[0].replace('$', '0x').replace('OVL', '0xD000'), 16); k = sy['phase'] - o; assert b[k] | b[k + 1] << 8 == sy['phase'], ('the two passes differ', out)
    return b
def art(rows, four=1):
    """rows of letters ('.' clear) -> a sprite for draw.asm"""
    w = len(rows[0]); rows = [r + '.' * (-w % 4) for r in rows]; w = len(rows[0]); n = w // 4 + 1; out = b''
    for sh in range(4) if four else (0, 2):
        for r in rows:
            r = '.' * sh + r + '.' * (n * 4 - w - sh)
            for c in range(n):
                q = r[c * 4:c * 4 + 4]; m = v = 0
                for ch in q: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else C[ch])
                out += bytes((m, v))
    sz = n * len(rows) * 2; return bytes((n, len(rows), four, sz & 255, sz >> 8)) + out
def word(b): return 'db ' + ','.join(map(str, b))
def artgroup(k, g): return '%s: dw %s\n' % (k, ','.join('%s_%d' % (k, i) for i in range(len(g)))) + ''.join('%s_%d: %s\n' % (k, i, word(art(a, 0))) for i, a in enumerate(g))
def pack(a): a = a.astype(np.uint8); return (a[..., 0::4] << 6 | a[..., 1::4] << 4 | a[..., 2::4] << 2 | a[..., 3::4]).tobytes()


# ---------------------------------------------------------------- the views from the lookout, and the scraps
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
def shot(img, far, cx, cy, s):
    """128 x 64 dots of the land with its middle at cx, cy, s dots to one: each dot is the commonest colour, or the next one in a fine pattern"""
    n = min(12, max(1, int(math.ceil(s * 1.5)))); u = np.arange(128 * n) + .5; v = np.arange(64 * n) + .5
    xs = np.clip((cx + (u / n - 64) * s).astype(int), 0, img.shape[1] - 1); ys = np.clip((cy + (v / n - 28) * s).astype(int), 0, img.shape[0] - 1); q = img[ys][:, xs]
    t = np.tile(BAY, (16, 32)); fade = np.repeat(np.repeat(t < (s - 1.6) / 1.8, n, 0), n, 1); q = np.where(fade, far[ys][:, xs], q)
    k = np.stack([(q == c).reshape(64, n, 128, n).mean((1, 3)) for c in range(4)]); 
    if s > 1.2: k = k * np.array([.92, 1.05, 1.12, 1.05])[:, None, None]
    o = np.argsort(-k, 0); a, b = np.take_along_axis(k, o[:1], 0)[0], np.take_along_axis(k, o[1:2], 0)[0]; return np.where(b / (a + b + 1e-9) > .5 * (.55 + .45 * t), o[1], o[0]) if s > 1.2 else o[0]
MAPX, MAPY = 280, 148                                                                   # how far the map of the land, five dots to one, can be moved
def mapat(x, y): f = lambda v, half, top: min(max(round((v / 5 - half) / 4) * 4, 0), top); return f(x, 64, MAPX), f(y, 28, MAPY)
def onmap(x, y): u, v = mapat(x, y); return (u + 64) * 5., (v + 28) * 5.                # the middle of a view that lies on the map dot for dot
def _map(a): z = np.load('build/land.npz'); return np.hstack([np.vstack([shot(z['img'][a], z['far'][a], 320 + 640 * i, 140 + 320 * j, 5.) for j in range(4)]) for i in range(4)])[:224]
def path(P, i):
    """where the view goes from lookout i: back until it sees its part of the land; from the last one all of it, and then to the face"""
    ease = lambda t: t * t * (3 - 2 * t); t0 = P.TOWERS[i]; tw = (t0[0], t0[1] - 12); far = i == 3; S_ = 16. if far else 5.; m = lambda v, half, size: min(max(v, half), size - half)
    mid = (P.W / 2, P.H / 2 + 4) if far else onmap(*t0); face = onmap(*P.T(760, 172)); near = 5.; out = []
    for k in range(40): t = ease(k / 39); s = math.exp(t * math.log(S_)); f = (s - 1) / (S_ - 1); out.append((tw[0] + (mid[0] - tw[0]) * f, tw[1] + (mid[1] - tw[1]) * f, s))
    out += [(*mid, S_)] * 30
    if not far: return out
    for k in range(30): t = ease(k / 29); s = math.exp(math.log(S_) + t * math.log(near / S_)); f = (S_ - s) / (S_ - near); out.append((mid[0] + (face[0] - mid[0]) * f, mid[1] + (face[1] - mid[1]) * f, s))
    return out + [(*face, near)] * 40
def _film(k):
    import paint as P
    i, a = k; z = np.load('build/land.npz'); img, far = z['img'][a], z['far'][a]; out = []; last = None
    for c in path(P, i):
        if c != last: f = shot(img, far, *c)
        out.append(f); last = c
    return np.array(out)
def films(P):
    """(lookout, age) -> its pictures; kept until the land changes"""
    keys = [(i, a) for a in range(4) for i in range(len(P.TOWERS))]; new = os.path.getmtime('build/land.npz'); fn = 'build/films.npz'
    if not os.path.exists(fn) or os.path.getmtime(fn) < new or 'map' not in np.load(fn):
        from multiprocessing import Pool
        with Pool(5) as p: got = p.map(_film, keys, 1); maps = np.hstack(p.map(_map, range(4), 1))
        np.savez(fn, map=maps, **{'f%d%d' % k: v for k, v in zip(keys, got)})
    z = np.load(fn); return {k: z['f%d%d' % k] for k in keys}
def scrap(img, x, y, k, mx, my):
    """a torn piece of the painting on a dark table"""
    r = random.Random(k); a = np.full((64, 128), 2, np.uint8); w, h = 92, 44; x0, y0 = 18, 6
    a[(np.add.outer(np.arange(64), np.arange(128)) % 8) == 0] = 0
    e = [[3 + 2 * math.sin(i * .5 + j * 2) + r.random() * 2 for i in range(130)] for j in range(4)]
    for j in range(h):
        for i in range(w):
            d = min(i - e[0][j], w - 1 - i - e[1][j], j - e[2][i] * .7, h - 1 - j - e[3][i] * .7)
            if d < -1.5: continue
            a[y0 + j, x0 + i] = 1 if d < 1.2 else img[y - h // 2 + j, x - w // 2 + i]
    for i in range(-4, 5):                                                             # the cross
        for o in (0, 1): a[y0 + h // 2 + my + round(i * .7), x0 + w // 2 + mx + i + o] = a[y0 + h // 2 + my - round(i * .7), x0 + w // 2 + mx + i + o] = 3
    return a


SIGNS = dict(ear=['STRIKE THE DRUM. HEAR IT OUT.|THEN PLAY IT BACK, CHIME BY|CHIME.', 'THE MITE IS BLIND. IT GOES|WHERE THE NOISE IS. STAND|STILL, OR RING A BELL.'],
             lung=['WHERE THERE IS NO FLOOR, WAIT|FOR THE BREATH AND LET IT|CARRY YOU. NEVER WHEN STILL.'], heart=['AT EVERY BEAT, WHAT WAS SHUT|OPENS. WHAT LEAPS UP|LIES FLAT AFTERWARDS.'],
             hand=['IT FEELS YOU WALK, AND PRESSES|DOWN. SOME STONES ONLY MOVE|UNDER A FINGER THAT HEAVY.', 'THERE IS NO PLATE IN HERE. IT|IS THE FINGER YOU MUST STRIKE,|WHILE IT PRESSES THE GROUND.'], dream=['TURN THE GLASS AND YOU SLEEP.|YOU CANNOT STRIKE YOUR OWN|FACE. ONLY YOUR OWN BACK.'])
def dungeon_files(words):
    w2 = lambda v: (int(v) & 255, int(v) >> 8); arts = dict(ear=dict(A_CHIME=S.CHIME, A_DRUM=[S.DRUM], A_MITE=S.MITE), lung=dict(A_COUGH=S.COUGH, A_STREAK=[S.STREAK]), heart=dict(A_CLOT=S.CLOT), hand=dict(A_FINGER=[S.FINGER], A_HURT=[S.HURT], A_NAIL=[S.NAIL]), dream=dict(A_SELF=S.SELF)); r = random.Random(5)
    for i, d in enumerate(U.D):
        n = d['name'].lower(); ox = i % 2 * 1024; fl = U.flags(d); num = lambda f: 255 if not f else 30 if f == 'note' else fl.index(f); th = []; b = d['boss']; q = lambda x: ox + x * 16
        for t in d['things']:
            shape = t[5:7] if len(t) > 5 else (0, 0)
            if t[0] in ('gate', 'lock', 'valve'): shape = (int(d['ways'][U.gate_way(d, t)][0] == 'h'), 0)
            th.append((U.TYPES[t[0]], *w2(q(t[1])), int(t[2] * 8), num(t[3]), t[4], *shape))
        ents = [(k, *w2(q(x)), int(y * 8), 0, r.randint(20, 60), (0, 2, 3, 1, 2)[k], 0, 0, 0) for k, x, y in d['ents']]; assert len(ents) <= INENTS; ents += [(0,) * 10] * (INENTS - len(ents)); mid = (b[0] + b[2] + 1) * 8
        with open('build/%s_head.inc' % n, 'w') as f:
            f.write(' dw things\n db %d\n dw %d\n db %d\n dw %d,%d,%d\n db %d,%d,%d\n dw name,signs,%s\n ds OVL+52-$\n %s\n' % (len(th), q(d['start'][0]), d['start'][1] * 8, q(b[0]), q(b[2] + 1), ox + mid, 52, BOSSHP[i], d['css'] * 16, 'A_CHIME,A_DRUM' if n == 'ear' else '0,0', word(v for e in ents for v in e)) + ''.join('FL_%s equ %d\n' % (k.upper(), j) for j, k in enumerate(fl)))
        with open('build/%s.inc' % n, 'w') as f:
            f.write('things: %s\nname: db %s\nsigns: dw %s\n' % (word(v for t in th for v in t), ','.join(str(GL.index(c)) for c in d['name'].rjust(5)), ','.join('sign%d' % j for j in range(len(SIGNS[n])))) + ''.join('sign%d: %s\n' % (j, words(t)) for j, t in enumerate(SIGNS[n])))
            f.write('NPITS equ %d\n' % len(d.get('pits', ())) + ''.join('%s dw %d,%d\n db %d,%d\n' % ('PITS:' if not j else '', q(x0), q(x1 + 1), y0 * 8, min(255, y1 * 8 + 8)) for j, (x0, y0, x1, y1) in enumerate(d.get('pits', ()))) + ''.join(artgroup(k, g) for k, g in arts[n].items()))
BOSSHP = [5, 6, 6, 8, 5]
def turning(a=6, n=40, b=8):
    """the glass turns (src/ov_turn.asm): where the grains of sand fall, row and dot from our middle, and half how wide the ring is on each row from it, in cells of four dots, size after size"""
    o = []
    for k in range(a):
        for i in range(n): t = (k + (i // 4 + .5) / (n // 4)) / a; r = 64 * (1 - t) ** .75 + 3; w = i % 4 * math.pi / 2 + 5.2 * t + .05 * math.sin(i * 2.4); o += [round(r * math.sin(w) * .62 + math.sin(i * 7.7)) & 255, round(min(63, max(-63, r * math.cos(w) + 1.5 * math.sin(i * 4.1)))) & 255]
    R = []
    for k in range(b + 1):
        r = 0 if not k else 8 + 92 * (k / b) ** 1.25
        R += [255 if d * 1.5 >= r else min(32, int(math.sqrt(r * r - (d * 1.5) ** 2) / 4)) for d in range(56)]
    return 'TURNA equ %d\nTURNN equ %d\nTURNB equ %d\nSAND: %s\nRINGS: %s\n' % (a, n, b, word(o), word(R))
def main():
    for d in ('build', 'release'): os.makedirs(d, exist_ok=True)
    if not os.path.exists('build/indoors.npz') or min(map(os.path.getmtime, ('build/land.npz', 'build/indoors.npz'))) < max(map(os.path.getmtime, ('tools/paint.py', 'tools/rooms.py'))): subprocess.check_call([sys.executable, 'tools/paint.py'])
    assert open('build/proof.txt').read().strip() == 'the quest holds', open('build/proof.txt').read()
    import paint as P
    z = np.load('build/land.npz'); img, sol = z['img'], z['sol']; W, H = P.W, P.H; import rooms as Q; z = np.load('build/indoors.npz'); inn, ins, links, links2 = z['img'], z['sol'], z['doors'].tolist(), z['doors2'].tolist(); CHESTS = [*P.CHESTS, (*Q.COAT, 2, 5), *((x, y, s, 16 + n) for x, y, s, n in P.PAGES + Q.PAGES), P.BROOCH, Q.TIN]; assert len(CHESTS) == FSPRING; IH = Q.IH; assert IH % 128 == 0
    film = films(P); scr = [scrap(img[0], x + d, y - d, k + 1, -d, d) for k, ((x, y), d) in enumerate(zip(P.SPOTS, (4, 6, 6)))]
    for i, a in enumerate(scr): Image.fromarray(P.PAL[0][a[:56]]).resize((512, 336), 0).save('build/scrap%d.png' % i)
    sh = Image.new('RGB', (4 * 346, 4 * 230))
    for i, (t, a, k) in enumerate([(0, 0, 60), (1, 0, 60), (2, 0, 60), (3, 0, 60), (0, 1, 60), (1, 1, 60), (2, 1, 60), (3, 1, 60), (3, 0, 20), (3, 1, 20), (3, 0, 130), (3, 1, 130), (0, 2, 60), (3, 2, 60), (3, 3, 60), (3, 2, 130)]): sh.paste(Image.fromarray(P.PAL[a & 1][film[t, a][k][:56]]).resize((340, 224), 0), (i % 4 * 346, i // 4 * 230))
    sh.save('build/film.png')
    land = []
    if not os.path.exists('build/dungeons.npz') or os.path.getmtime('build/dungeons.npz') < os.path.getmtime('tools/dungeon.py'): subprocess.check_call([sys.executable, 'tools/dungeon.py'])
    z = np.load('build/dungeons.npz'); dimg, dsol = z['img'], z['sol']
    for pic in (img[0], img[1], inn[0], inn[1], *dimg, img[2], img[3], inn[2], inn[3]):
        wide = np.pad(pic, ((0, 0), (0, 2)), mode='edge')
        for cy in range(len(pic) // 32):
            for cx in range(W // 64):
                for q in (0, 2): land.append(pack(wide[cy * 32:cy * 32 + 32, cx * 64 + q:cx * 64 + q + 64]))
    land = b''.join(land); ez = np.load('build/extra.npz'); SHEETS_ = [img[0], img[1], inn[0], inn[1], *dimg, img[2], img[3], inn[2], inn[3]]; SOL_ = [sol[0], sol[1], ins[0], ins[1], *dsol, sol[2], sol[3], ins[2], ins[3]]; at_ = {0: 0, 1: 1, 2: 2, 3: 3, 4: 7 + 0, 5: 8, 11: 9, 12: 10}; at_[4], at_[5] = 4 + len(dimg), 5 + len(dimg); at_[11], at_[12] = at_[4] + 2, at_[4] + 3
    def pieces(pic): w_ = np.pad(pic, ((0, 0), (0, 2)), mode='edge'); return np.array([[b''.join(pack(w_[cy * 32:cy * 32 + 32, cx * 64 + q:cx * 64 + q + 64]) for q in (0, 2)) for cx in range(W // 64)] for cy in range(len(pic) // 32)], object)
    def frame(m): q = np.argwhere(m); (y0, x0), (y1, x1) = q.min(0), q.max(0); return int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1)
    zmap = b''.join(pieces(np.load('build/films.npz')['map']).ravel()); assert len(zmap) == 112 * UNIT
    extra = b''; xsol = b''; VAR = []; SVAR = []; known = {}
    for n, sh in sorted({(k.split('_')[0], int(k.split('_')[2])) for k in ez.files}, key=lambda t: (t[0] != 'niche', t)):      # (the open wall goes before the hand on it)
        if sh not in known: known[sh] = pieces(SHEETS_[at_[sh]])
        new = pieces(ez['%s_0_%d' % (n, sh)]); m = new != known[sh]; under = '%s_2_%d' % (n, sh)
        if under in ez.files: m |= new != pieces(ez[under])
        x0, y0, w, h = frame(m); cond = {'spring': ('opened+%d' % FSPRING, 1), 'shed': ('opened+%d' % FSHED, 1), 'niche': ('opened+%d' % FNICHE, 1)}.get(n, ('got', 2)); VAR.append((*cond, sh, x0, y0, w, h, len(land) // 1024 + len(extra) // 1024)); extra += b''.join(new[y, x] for y in range(y0, y0 + h) for x in range(x0, x0 + w))
        s, s0 = ez['%s_1_%d' % (n, sh)], SOL_[at_[sh]]
        if (s != s0).any():
            blk = lambda q: q.reshape(len(q) // 32, 32, W // 512, 128).any((1, 3)); x0, y0, w, h = frame(blk(s != s0)); SVAR.append((*cond, sh, x0, y0, w, h, len(xsol) // 512)); xsol += b''.join(np.packbits(s[y * 32:y * 32 + 32, x * 128:x * 128 + 128].astype(np.uint8), axis=1).tobytes() for y in range(y0, y0 + h) for x in range(x0, x0 + w))
    print('put in place of others: %d pieces, %d blocks of what is solid' % (len(extra) // 1024, len(xsol) // 512)); assert len(extra) % 1024 == len(xsol) % 512 == 0; land += extra; XSOL = len(land) // 512; land += xsol
    # who lives where: only where we can get to.  1 thistleback 2 husk 3 crow 4 toad; the odds in each part of the land (paint.region)
    wz = np.load('build/walk.npz'); walk = wz['c']; reg = P.region(); rr = random.Random(8); people = []; pool = P.pools()
    ODDS = [['1111', '11113', '1123', '1444', '1113', '1223', '1133'], ['2221', '2223', '2233', '2224', '2221', '2233', '2233']]; quiet_ = [(P.START, 95)] + [((c[0], c[1]), 44) for c in P.CHESTS] + [(t, 40) for t in P.TOWERS] + [(P.BROW, 90)]
    for a in (0, 1):
        got = []; cell = {}
        while len(got) < ENTS:
            x, y = rr.randrange(20, W - 20, 2), rr.randrange(30, H - 10)
            if not walk[a][y, x // 2] or any(math.hypot(x - q[0], y - q[1]) < d for q, d in quiet_) or any(math.hypot(x - g[1], (y - g[2]) * 1.5) < 84 for g in got): continue
            kind = int(rr.choice(ODDS[a][reg[y, x]]))
            if kind == 4 and a == 0 and pool[y, x] > 22: kind = 1
            got.append((kind, x, y))
        people += [(k, x & 255, x >> 8, y & 255, y >> 8, rr.randint(20, 60), (0, 2, 3, 1, 2)[k], 0, 0, 0) for k, x, y in got]
    for a in (0, 1):                                                                    # and underground
        got = []; far = [((x, y), 40) for _, (x, y), k in Q.DOORS if k > Q.NH] + [(Q.DRUM, 40)]
        while len(got) < INENTS:
            x, y = rr.randrange(8, 1530, 2), rr.randrange(Q.CY, Q.CY + Q.CH - 6)
            if x > 1280 and sum(g[1] > 1280 for g in got) >= 2 or not walk[a][H + y, x // 2] or any(math.hypot(x - q[0], y - q[1]) < d for q, d in far) or any(math.hypot(x - g[1], (y - g[2]) * 1.5) < 44 for g in got): continue
            got.append((int(rr.choice('1124' if a == 0 else '2221')), x, y))
        people += [(k, x & 255, x >> 8, y, 0, rr.randint(20, 60), (0, 2, 3, 1, 2)[k], 0, 0, 0) for k, x, y in got]
    T = dict(t_press='PRESS FIRE', t_nohill='THAT IS NOT A HILL ...', t_sleeps='THE HILL SLEEPS. FOR NOW.', m_start='THE GROUND SHOOK LAST NIGHT.|YOUR MASTER LEFT YOU A CHEST|BESIDE THE DOOR.',
             m_scrap1="A SCRAP OF THE OLD MAP!|'DIG WHERE IT SHOWS.'|W: LOOK AT IT AGAIN", m_scrap2='ANOTHER SCRAP, A CENTURY OLD.|WATER ALL ROUND, AND A BOAT.|BUT IT IS DRY NOW ...', m_scrap3='THE LAST SCRAP.|A WELL, ACROSS THE GREAT|RIVER, ON THE HILL.',
             m_glass='BURIED DEEP: AN HOURGLASS!|TURN IT, AND SO TURNS THE|AGE.  RETURN: TURN IT', m_blade='AN IRON BLADE FOR THE SPADE.|IT BITES TWICE AS DEEP,|AND SPLITS CRACKED STONE.', m_bell='A BELL, STILL WARM.|IT WANTS TO BE RUNG WHERE|THE HILL IS AWAKE.', m_inway='THE GLASS WILL NOT TURN.|SOMETHING STANDS HERE|IN THE OTHER AGE.',
             m_heart='A HEART OF RED GLASS.|YOU CAN BEAR MORE NOW.', m_crack='THE STONE IS CRACKED, BUT|WOOD ONLY GLANCES OFF IT.', m_rest='YOU REST UP HERE, AND WRITE|IT ALL DOWN.  IF YOU FALL, YOU|WAKE HERE.  - SAVED -', m_nosave='YOU REST, BUT THE CARD DID|NOT TAKE IT.  - NOT SAVED -',
             m_nobell='IT DOES NOT EVEN BLINK.|SOMETHING MUST BE ABLE|TO MAKE IT SLEEP.', m_dead='DARKNESS ...|BUT SOMETHING SMALL KNOWS|THE WAY BACK.', m_end='BOTH EYES CLOSE. THE GROUND|BREATHES OUT. A HUNDRED YEARS|OF GRASS GROW IN A MOMENT.')
    T.update(m_coat='A COAT OF THICK FELT. EVERY|OTHER BLOW WILL NOT HURT.', m_bed='YOU SLEEP, AND DREAM OF THE|HILL.  IF YOU FALL, YOU WAKE|HERE.  - SAVED -', t_books='WHOSE STORY?  W:BACK TO TITLE', t_new='  A NEW ONE', t_erase='RETURN:TEAR UP T:TUNE S:SOUND', t_sure='RETURN AGAIN: TEAR IT UP!', m_honey='TAKE A JAR OF HONEY. IF YOU|FALL, IT PUTS YOU BACK ON|YOUR FEET. COME FOR MORE.', m_honey2='YOU STILL HAVE YOUR JAR.|COME BACK WHEN IT IS EMPTY.',
             m_warm='IT IS WARM IN HERE. SLOWLY,|VERY SLOWLY, THE WALLS|BREATHE.', m_ear='THE BELL RINGS IN ITS EAR.|FAR AWAY TWO EYES FLINCH,|AS IF EACH HAD FELT A BLOW.', m_sweet='THE HONEY! IT PUTS YOU|BACK ON YOUR FEET.', m_locked='LOCKED. SOMEBODY KEPT|A KEY FOR THIS.', m_key='A KEY OF YELLOW BONE.', m_note='A PIECE OF AN OLD LULLABY!|SOMETHING LETS GO OF YOU.', m_honey3='A JAR OF HONEY, AND YOU|FEEL WHOLE AGAIN.', m_edge='A WHETSTONE OF RED GLASS.|YOUR BLADE IS KEEN NOW: TWO|BLOWS IN ONE.', m_noglass='THE SAND DOES NOT RUN|IN HERE.', m_asleep='BOTH EYES CLOSE. FOR NOW. BUT|SOMETHING HUMS BEHIND THE|DRUM IN ITS EAR.')
    T.update(m_part1='THERE IS RED SAND IN THE GLASS|NOW. IT KNOWS ANOTHER AGE: ONE|OF CROWNS, WALLS AND MINES.', m_part2='A SLOW, DEEP PART. THE MINERS|HUM IT, AND DO NOT KNOW WHY.|ON ITS CHEST STANDS A CASTLE.', m_part3='BLACK SAND RUNS IN THE GLASS.|NOW IT KNOWS WHAT COMES AFTER|EVERYTHING ELSE.', m_part4='FOUR PARTS. THE LAST ONE IS IN|A DREAM. WHERE IT SLEEPS BEST,|GO UP TO ITS CLOSED EYE.', m_part5='THAT IS ALL OF IT. IN THE|GREEN AGE, GO UP TO ITS BROW,|BETWEEN THE EYES, AND SING.')
    NEXT = ['YOUR MASTER LEFT YOU A CHEST,|JUST RIGHT OF THE COTTAGE|DOOR. OPEN IT.', 'DIG WHERE THE SCRAP SHOWS: A|BENT TREE. NORTH THROUGH THE|CLIFF, THEN THE OLD WOOD.', 'GO HOME AND TURN THE GLASS.|A HUNDRED YEARS ON, SEE WHAT|IS IN THE CHEST BY THE DOOR.', 'IN THE GREY AGE, EAST IN THE|MARSH, FIND THE WRECKED BOAT.|TURN THE GLASS THERE, AND DIG.',
            'SPLIT THE CRACKED STONE NORTH|OF THE MARSH. ON THE MOOR, IN|THE GREEN AGE: A STONE RING.', 'THE WELL ON THE SCRAP IS EAST|OF THE GREAT RIVER. CROSS IN|THE GREY AGE, DIG IN GREEN.', 'NORTH OF THE WELL THE HILL HAS|A FACE. IN THE GREY AGE STRIKE|EACH EYE WHILE IT IS OPEN.',
            'THE HILL HUMS. GREY AGE, EAST|OF ITS FACE: GO INTO THE EAR,|AND STRIKE THE DRUM.', 'TURN THE GLASS TO THE CROWN|AGE. THE MINE IN THE HILL,|EAST OF THE CASTLE, BREATHES.', 'IN THE CROWN AGE A CASTLE|STANDS ON THE CHEST OF THE|HILL. GO IN BY ITS GATE.', 'IN THE GONE AGE IT LEFT A HAND|BEHIND, EAST OF THE CRATER. GO|IN BETWEEN THE FINGERS.', 'ONE PART OF THE SONG IS LEFT,|IN A DREAM. IN THE GREEN AGE,|GO UP TO ITS CLOSED LEFT EYE.', 'YOU KNOW THE WHOLE LULLABY. IN|THE GREEN AGE, GO UP TO ITS|BROW, BETWEEN THE EYES.',
            'THE DRUM PLAYS A TUNE. STRIKE|THE CHIMES IN THE SAME ORDER.|ONE THING HERE HATES CHIMES.', 'THE WIND BLOWS IN, RESTS, AND|BLOWS OUT. CROSS THE PITS WITH|IT. STRIKE WHILE IT IS STILL.', 'THE FLOOR IS SAFE BETWEEN TWO|BEATS. A PLATE HOLDS A GATE|OPEN, BUT NOT FOR LONG.', 'A FINGER LANDS WHERE YOU ARE.|USE IT TO PRESS PLATES. IN THE|LAST ROOM, STRIKE IT INSTEAD.', 'THE GLASS TURNS THE DREAM|OVER, AND LEFT WITH RIGHT. THE|LAST ONE FEARS FOR ITS BACK.']
    T.update({'m_next%d' % i: v for i, v in enumerate(NEXT)})        # what to do next, stage by stage, and inside the five (tools.asm: hint)
    TT = {k: T.pop(k) for k in ('t_press', 't_books', 't_new', 't_erase', 't_sure', 'm_end', 't_sleeps')}; TT.update(t_how='YOU KNOW IT ALL. DO YOU ...', t_ans0='SING IT TO ITS END', t_ans1='SING IT BACKWARDS', t_ans2='RING THE BELL INSTEAD', t_ans3='NOT YET', m_whole='AND HIS BOOK IS WHOLE. THE|LAST PAGE IS BLANK. HE LEFT|IT FOR YOU TO DRAW.', m_gently='BACKWARDS, SOFTLY. THE GROUND|OPENS ONE EYE. THEN, WITH|GREAT CARE, IT GETS UP.', m_badly='YOU RING IT WITH ALL YOUR|MIGHT. IT REMEMBERS THE|SPADES, AND THE CASTLE.',
              m_gone='IT NEVER LOOKED BACK. BUT ON|CLEAR DAYS THERE IS A NEW|ISLAND, AND IT SNORES.', m_maps='THE MAPS ARE ALL WRONG NOW.|SOMEBODY MUST WALK OUT, AND|DRAW NEW ONES.', m_under="UNDER THE BED YOUR MASTER LEFT|ONE MORE NOTE: 'I COULD NOT|CHOOSE EITHER. THANK YOU.'", m_fin='THAT IS ONE WAY IT ENDS.|YOUR BOOK KEEPS THE PLACE|WHERE YOU CHOSE.')
    for k, v in [*T.items(), *TT.items()]: assert max(map(len, v.split('|'))) <= 30 and v.count('|') < 3, (k, v)
    said = [*(('f_' + k, v) for k, v in [*FOLKS.items(), *LATER.items()]), *SAID.items(), *(('m_page%d' % i, v) for i, v in enumerate(PAGES)), *((k, v) for k, v in T.items() if k[:2] == 'm_')]; ID = {k: i for i, (k, _) in enumerate(said)}; assert len(said) <= 160 and len(ID) == len(said)
    texts = bytearray(16384)
    for i, (k, v) in enumerate(said): assert max(map(len, v.split('|'))) <= 30 and v.count('|') < 3, (k, v); q = bytes(int(c) for c in words(v)[3:].split(',')); assert len(q) <= 102; at = i // 5 * 512 + i % 5 * 102; texts[at:at + len(q)] = q
    print('%d things are said, of 160' % len(said))
    groups2 = []                                                                        # and in the later ages: guards for husks in one, shades in the other
    for a in (2, 3):
        got = []; quiet2 = [(P.START, 95)] + [(t, 40) for t in P.TOWERS] + [((q[0], q[1]), 46) for q in P.OUTFOLK[a]] + ([(P.CASTLE, 50), (P.MINE, 50)] if a == 2 else [(P.HAND, 60)]) + [(e, 40) for e in P.EYES]
        while len(got) < ENTS2:
            x, y = rr.randrange(20, W - 20, 2), rr.randrange(30, H - 10)
            if not wz['e'][a][y, x // 2] or any(math.hypot(x - q[0], y - q[1]) < d for q, d in quiet2) or any(math.hypot(x - g[1], (y - g[2]) * 1.5) < 84 for g in got): continue
            got.append((int(rr.choice((['1122', '1112', '1223', '1444', '1222', '2233', '1233'] if a == 2 else ['22335'] * 7)[reg[y, x]])), x, y))
        b = b''.join(bytes((k, x & 255, x >> 8, y & 255, y >> 8, rr.randint(20, 60), (0, 2, 3 + a % 2, 1, 2, 1)[k], 0, 0, 0)) for k, x, y in got)
        got = []; far = [((x, y), 40) for _, (x, y), k in Q.DOORS if k > Q.NH] + [((x, y), 30) for x, y, s_, _ in Q.PAGES if s_ == 9 + a]      # and in the dark
        while len(got) < INENTS:
            x, y = rr.randrange(8, 1530, 2), rr.randrange(Q.CY, Q.CY + Q.CH - 6)
            if x > 1280 and sum(g[1] > 1280 for g in got) >= 2 or not wz['e'][a][H + y, x // 2] or any(math.hypot(x - q[0], y - q[1]) < d for q, d in far) or any(math.hypot(x - g[1], (y - g[2]) * 1.5) < 44 for g in got): continue
            got.append((int(rr.choice('5512' if a == 2 else '5525')), x, y))
        b += b''.join(bytes((k, x & 255, x >> 8, y, 0, rr.randint(20, 60), (0, 2, 3 + a % 2, 1, 2, 1)[k], 0, 0, 0)) for k, x, y in got); at = AGEX + 15 + 7 * len(P.OUTFOLK[a]); arts = b''; ptr = []; text = b''
        for f in [*(S.GUARD if a == 2 else S.SHADE), *S.MOTH]: ptr.append(at + len(arts)); arts += art(f, 0)
        fk = b''
        for x, y, k, w in P.OUTFOLK[a]: fk += bytes((x & 255, x >> 8, y & 255, y >> 8, k, ID['f_' + w], 0))
        b += b''.join(bytes((v & 255, v >> 8)) for v in ptr + [AGEX + 15]) + bytes((len(P.OUTFOLK[a]),)) + fk + arts + text; print('age %d: everybody, their drawings and words %d of 2048' % (a, len(b))); assert len(b) <= UNIT; groups2.append(b)
    u = FILMU; tower = []; filmat = {}
    for a2 in (0, 2):
        for i in range(len(P.TOWERS)):
            for a in (a2, a2 + 1): filmat[i, a] = u; u += len(film[i, a])
    if not os.path.exists('build/giant.npz') or os.path.getmtime('build/giant.npz') < os.path.getmtime('tools/giant.py'): subprocess.check_call([sys.executable, 'tools/giant.py'])
    z = np.load('build/giant.npz'); gf = [z['f%d' % i] for i in range(3)]; gat = []
    for f in gf: gat.append(u); u += len(f)
    for i in range(len(P.TOWERS)):
        t = P.TOWERS[i]; tower.append((t[0], t[1] + 2, filmat[i, 0], filmat[i, 1], len(film[i, 0]), int(i == 3)))
    LANDU = u; SONGU = LANDU + -(-len(land) // UNIT); MAPU = SONGU + 7; PLAYU = MAPU + 112; KERNU = PLAYU + 2; REELU = KERNU + 8; reels = cine.clips(); rlen = [3 + 7 * n for _, n in reels]; total = REELU + -(-sum(rlen) // 4); total += total & 1; LOADU = total; total += 4
    b = bytearray(b'TORWAKE1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    pat = bytes(b); s1 = s2 = 0
    for v in pat: s1 = (s1 + v) & 255; s2 = (s2 + s1) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    src = ['build.py', 'tools/paint.py', 'tools/sprites.py', 'tools/rooms.py', 'tools/music.py', 'tools/dungeon.py', 'tools/giant.py', 'tools/cine.py', 'tools/score.py', 'tools/reel.py', 'tools/kernel.py', 'tools/brush.py', 'tools/scenes1.py', 'tools/scenes2.py', 'tools/scenes3.py', 'tools/scenes4.py', 'tools/scenes5.py', 'tools/scenes6.py', 'tools/scenes7.py', 'tools/scenes8.py', 'tools/dev.py', 'tools/easel.py', 'tools/relief.py'] + sorted('tools/easel/' + f for f in os.listdir('tools/easel')) + sorted('src/' + f for f in os.listdir('src')); ident = zlib.crc32(b''.join(open(f, 'rb').read() for f in src)) & 0xFFFF
    w2 = lambda v: (v & 255, v >> 8); dx_, dy_ = P.late_door(P.LATEHOUSES[4]), P.LATEHOUSES[4][1] + 5
    #        where; on which sheet; how near; what it takes; what it leaves done (255 nothing, 254 it is the bees); the words; those for the next time (0 none)
    DEEDS = [(*P.SPRING, 0, 34, 20, 0, FSPRING, 'm_spring', 'm_spring2'), (dx_, dy_, 4, 13, 10, 0, FSHED, 'm_shed', 'm_shed2')] + [(dx_, dy_, s_, 13, 10, 0, 254, 'm_bees', 'm_ruin') for s_ in (1, 5)] + [(x, y, s_, 16, 12, 2, *((FNICHE, 'm_hand', 0) if k == 'hand' and s_ == 12 else (255, 'm_glass2' if k == 'hand' else 'm_mark%d' % i, 0))) for i, (x, y, k) in enumerate(Q.MARKS) for s_ in (11, 12)]
    TTUNES = 'COAST VALE MOOR STARE WOOD MARSH HEAD ASH MARCH'.split()                       # (the tour's number is one ahead when it runs)
    tours = [(140, 664, 340, 770, 0), (560, 250, 860, 90, 0), (1490, 300, 1380, 430, 1), (20, 60, 260, 260, 0), (600, 850, 760, 700, 0), (1420, 300, 1620, 400, 0), (1700, 800, 1900, 640, 1), (1440, 760, 1620, 740, 2), (1920, 60, 1780, 200, 0)]
    K = dict(**TU.const(), MENUU=OVERU + 3 * OVERS.index('sound') + 2, TURNU=OVERU + 3 * OVERS.index('sound') + 1, FILM_RIDE=[n for n, _ in reels].index('ride_000'), PLAYU=PLAYU, KERNU=KERNU, KERN_ORG=reel.KERN_ORG, **{'FILM_' + n.upper(): i for i, (n, _) in enumerate(reels) if n[:5] != 'ride_'}, NSONGS=len(M.SONGS), MAPP=(MAPU - LANDU) * 2, MAPRIGHT=MAPX, MAPDOWN=MAPY, SONGS=SONGU * 4, LOWA=M.LOWA, LOWB=M.LOWB, FSPRING=FSPRING, FSHED=FSHED, FNICHE=FNICHE, TINCHEST=len(CHESTS) - 1, SPRINGX=P.SPRING[0], SPRINGY=P.SPRING[1] + 1, PLUGX=P.PLUG[0], PLUGY=P.PLUG[1] + 1, NVAR=len(VAR), NSVAR=len(SVAR), NDEEDS=len(DEEDS), TEXTS=TEXTU * 4, NLINKS=len(P.OAKS) + len(P.ROPES), NGIFTS=len(GIFTS), M_PAGES=ID['m_page0'], NEXT=ID['m_next0'], M_LEVELS=ID['m_level1'], AGEX=AGEX, ENTS2=ENTS2, EARX=links[18][0], EARY=links[18][1], NPLACES=5, FAROFF=filmat[0, 2] - filmat[0, 0], NIGHTU=gat[0], NIGHTN=len(gf[0]), SEAU=gat[1], SEAN=len(gf[1]), BADU=gat[2], BADN=len(gf[2]), SEEN=14, OVL=OVL, OVERU=OVERU, OV_TITLE=OVL, OV_ENDING=OVL + 3, **{'OV_' + n: OVL + 3 * i for i, n in enumerate('FIRST LAST DRAW USE STRIKE SOLID GLASS LOOK FIND'.split())}, PATSUM=s2 << 8 | s1, IDENT=ident, PATU=PATU, DATAU=DATAU, NDATA=NDATA, PEOPLEU=PEOPLEU, ENTS=ENTS, INENTS=INENTS, INROWS=IH, NDOORS=len(links) + len(links2), NFOLK=len(Q.FOLK) + 2, SOLIDS=SOLIDU * 4, SCRAPU=SCRAPU, FARU=filmat[3, 0], FARN=len(film[3, 0]), LANDS=LANDU * 4, WROWS=H, WDOTS=W, TOURS=len(tours),
             STARTX=P.START[0], STARTY=P.START[1], NTOWERS=len(P.TOWERS), SAVES=SAVEU * 4, SAVEV=SAVEV, NHOUSES=Q.NH, NROOMS=len(Q.ROOMS), NCHESTS=len(CHESTS), **{'S_' + n.upper(): i + 1 for i, n in enumerate(M.NAMES)}, NSTONES=len(P.BOULDERS), STONED=P.BD, STONER=P.BR,
             EYE1X=P.EYES[0][0], EYE2X=P.EYES[1][0], EYEMX=(P.EYES[0][0] + P.EYES[1][0]) // 2, EYEY=P.EYES[0][1], **{k: len(GL) + 2 * i for i, k in enumerate(ICONS)})
    with open('build/const.inc', 'w') as f: f.writelines('%s equ %d\n' % kv for kv in K.items())
    with open('build/font.inc', 'w') as f:
        for n, g2 in (('font', lambda v: v), ('font2', lambda v: v & (0xAA | v >> 1))): f.write(n + ': db %s\n' % ','.join(str(g2(v)) for g in [glyph(c) for c in GL] + [h for s in ICONS.values() for h in icon(s)] for v in g))
    pan = lambda s: 'db ' + ','.join(str(GL.index(c)) for c in s.ljust(32)[:32])
    import dev; dev.write([q for q in reels if q[0][:5] != 'ride_'], links, words, pan)
    groups = dict(A_HERO=S.HERO, A_BLINK=[S.BLINK], A_TINY=[S.TINY], A_SPADE=S.SPADES, A_EFFORT=S.EFFORT, A_GLINT=S.GLINT, A_STAR=[S.STAR], A_CLOD=[S.CLOD], A_MOUND=[S.MOUND], A_THISTLE=[S.THISTLE1, S.THISTLE2], A_HUSK=S.HUSK, A_CHEST=[S.CHEST0, S.CHEST1], A_HEART=[S.HEART], A_ROCK=[S.ROCK], A_SHADOW=[S.shadow(16, 7), S.shadow(9, 4)], A_BITS=[S.BITS], A_COIL=[S.COIL], A_PUPIL=[S.PUPIL], A_LID=[S.LID], A_CROW=[S.CROW1, S.CROW2], A_TOAD=[S.TOAD1, S.TOAD2], A_SHOT=[S.SHOT], A_STONE=[S.STONE], A_FOLK=S.FOLK, A_OAK=[S.OAK], A_SPROUT=[S.SPROUT], A_BIRD=[S.BIRD0], A_BARS=[S.BARS, S.BARSV], A_DOWN=[S.DOWN], A_ARM=[S.ARM], A_LOCK=[S.LOCK])
    CH = ['SETTING OUT', 'A SCRAP', 'THE GLASS', 'TWO SCRAPS', 'THE BLADE', 'THREE SCRAPS', 'THE BELL', 'IT SLEEPS', 'ONE PART', 'TWO PARTS', 'THREE PARTS', 'FOUR PARTS', 'THE LULLABY']
    open('build/music.inc', 'w').write(M.include() + 'CHAPTERS: dw %s\n' % ','.join('c_%d' % i for i in range(len(CH))) + ''.join('c_%d: %s\n' % (i, words(' ' + c)) for i, c in enumerate(CH)))
    with open('build/text.inc', 'w') as f:
        for k, v in T.items():
            if k[:2] != 'm_': f.write('%s: %s\n' % (k, words(v)))
        f.writelines('%s equ %d\n' % kv for kv in ID.items())
    w2 = lambda *v: tuple(b for q in v for b in (q & 255, q >> 8)); half = lambda r, k: [255 if q > r else int(round(k * math.sqrt(1 - (q / r) ** 2) / 4)) for q in range(27)]
    with open('build/tools.inc', 'w') as f:
        f.write('LINKS: %s\nGIFTS: %s\nTOWERS: %s\nBIRDS: dw t_to0,t_to1,t_to2,t_to3,t_to4\nDARK0: %s\nDARK1: %s\n' % (word(v for i, (p, q, m) in enumerate([(p, q, 14) for p, q in P.OAKS] + P.ROPES) for v in (*w2(*p, *q), m, 1 << i)), word(v for w, r, a, b, c, t in GIFTS for v in (ID['f_' + w], r, a, b, c, ID[t])), word(v for t in tower for v in w2(*t[:4]) + t[4:]), word(half(9, 13)), word(half(26, 42))))
        f.write(''.join('%s: %s\n' % (n, '\n '.join('dw %s\n db %d,%d,%d,%d,%d,%d\n dw %d' % (a, m, s_, x, y, w, h, i) for a, m, s_, x, y, w, h, i in [(*v[:7], v[7] + (n == 'SVARIANTS') * (LANDU * 4 + XSOL - SOLIDU * 4)) for v in l])) for n, l in (('VARIANTS', VAR), ('SVARIANTS', SVAR))) + 'DEEDS: %s\n' % word(v for x, y, *q, t1, t2 in DEEDS for v in (*w2(x), *w2(y), *q, ID[t1], ID[t2] if t2 else 0)))
        f.write(''.join('P_%s: dw m_%s\n' % (k.upper(), k) for k in ('sprout', 'earth', 'planted', 'posts', 'bird')) + ''.join('%s: %s\n' % (k, words(v)) for k, v in dict(t_where='WHERE TO?', t_to0='THE VALE', t_to1='THE MOOR', t_to2='THE MARSH', t_to3='THE COAST', t_to4='STAY HERE', t_notyet='. . .').items()))
    with open('build/menu.inc', 'w') as f:
        f.write(''.join('%s: %s\n' % (k, words(v)) for k, v in dict(t_next='THE LAST THING YOU WROTE DOWN:', t_paused='THE GAME WAITS.', t_lost='WHAT YOU DID SINCE YOU LAST|SAVED WILL BE LOST.', t_pages='PAGES OF HIS BOOK: ', t_of12=' OF 12', t_call='RETURN: CALL THE BIRD').items()) + ''.join('%s: %s\n' % (k, '\n '.join(words(v) for v in t)) for k, t in dict(t_things=('ACORNS ', 'LAMP ', 'ROPE ', 'WHISTLE'), t_choices=('MAP AND NOTES', 'SATCHEL', 'GO ON', 'EXIT GAME'), t_sure2=('GO ON', 'EXIT GAME')).items()))
    with open('build/art.inc', 'w') as f, open('build/art_land.inc', 'w') as fl, open('build/art_title.inc', 'w') as ft, open('build/art_dung.inc', 'w') as fd:
        ft.write(''.join('%s: %s\n' % (k, words(v)) for k, v in TT.items()) + 'pan_night: %s\n' % pan(''))
        f.write('pan_title: %s\npan_green: %s\n %s\n %s\n %s\n' % (pan(' TORWAKE       ONE LAND, 4 AGES'), pan(' ' * 27 + 'GREEN'), pan(' ' * 27 + ' GREY'), pan(' ' * 27 + 'CROWN'), pan(' ' * 27 + ' GONE')))
        ft.write('TTUNES: db %s\n' % ','.join('TN_' + n for n in TTUNES)); ft.write('TOUR: %s\n' % word(v for t in tours for v in (t[0] & 254, t[0] >> 8, t[1] & 255, t[1] >> 8, t[2] & 254, t[2] >> 8, t[3] & 255, t[3] >> 8, t[4])))
        w2 = lambda *v: tuple(b for q in v for b in (q & 255, q >> 8))
        fl.write('CHESTS: %s\nSTONES: %s\nSPOTS: %s\n' % (word(v for x, y, a, k in CHESTS for v in w2(x, y) + (a, k)), word(v for q in P.BOULDERS for v in w2(*q)), word(v for q in P.SPOTS for v in w2(*q))))
        fl.write('PLACES: %s\n' % word(v for s_, (x, y), to, need in ((4, P.MINE, 2, 0), (4, P.CASTLE, 3, 0), (5, P.HAND, 4, 0), (0, (P.EYES[0][0], P.EYES[0][1] + 12), 5, 15), (0, P.BROW, 200, 31)) for v in (s_, *w2(x, y + 2), to, need))); f.write('P_PARTS: dw m_part1,m_part2,m_part3,m_part4,m_part5\n')
        fl.write('M_SCRAPS: dw m_scrap1,m_scrap2,m_scrap3\nM_SPOTS: dw m_glass,m_blade,m_bell\nP_HEART: dw m_heart\nP_CRACK: dw m_crack\nP_NOBELL: dw m_nobell\n')
        say = list(FOLKS); folk = [((2 + a if a < 2 else 9 + a), *w2(k * 128 + x), y, art, dict(bed=0, honey=1).get(w, 3 + say.index(w) if w in say else -1)) for a, k, x, y, art, w in Q.FOLK] + [(s_, *w2(Q.DRUM[0]), Q.DRUM[1], 255, 2) for s_ in (2, 3)]
        f.write('P_REST: dw m_rest\nP_NOSAVE: dw m_nosave\nP_SWEET: dw m_sweet\nP_LOCKED: dw m_locked\nP_KEY: dw m_key\nP_NOTE: dw m_note\nP_HONEY3: dw m_honey3\nP_EDGE: dw m_edge\nP_NOGLASS: dw m_noglass\n'); fl.write('P_ASLEEP: dw m_asleep\n'); fl.write('P_TIN: dw m_tin\nP_BROOCH: dw m_brooch\nP_COAT: dw m_coat\nP_BED: dw m_bed\nP_HONEY: dw m_honey\nP_HONEY2: dw m_honey2\nP_WARM: dw m_warm\nP_EAR: dw m_ear\nFOLKSAY: dw %s\nFOLK: %s\n' % (','.join('f_' + w for w in say), word(v for q in folk for v in q)))
        fl.write('DOORS: %s\n' % word(v for x, y, ix, iy, k in links + [(*q[:4], q[4] | 128) for q in links2] for v in (*w2(x, y, ix), iy, k))); f.write('ROOMS: %s\n' % (word(v for x0, y0, x1, y1 in Q.ROOMS + [(i % 2 * 1024, 0, i % 2 * 1024 + 1024 - 128, 200) for i in range(5)] for v in (*w2(x0), y0, *w2(x1), y1))))
        for k, g in groups.items(): (fl if k in ('A_ARM', 'A_FOLK', 'A_PUPIL', 'A_LID') else fd if k in ('A_BARS', 'A_DOWN') else f).write(artgroup(k, g))
        ft.write('A_LOGO: %s\n' % word(art(S.logo(), 0)))
    sound_file(words, pan); dungeon_files(words); ease = [round(65535 * t * t * (3 - 2 * t)) for t in (i / 255 for i in range(256))]
    open('build/score_land.inc', 'w').write(' db %s\n' % ','.join('TN_' + n.upper() for a in TU.WHERE for n in a))
    open('build/away.inc', 'w').write('EASE: dw %s\npan_look: %s\n' % (','.join(map(str, ease)), pan(' LOOK ABOUT         FIRE: DOWN')) + artgroup('A_FALLEN', [S.FALLEN]) + artgroup('A_LIGHT', [S.LIGHT0, S.LIGHT1]) + artgroup('A_SPARK', [S.SPARK]) + artgroup('A_WINGS', [S.BIRD1, S.BIRD2]) + 't_fell: %s\n' % word(M.tune('fell')) + 'TLOOK: %s\n' % word(v for i, t in enumerate(P.TOWERS) for q in (*mapat(*(P.T(760, 172) if i == 3 else t)), round(t[0] / 5), round(t[1] / 5)) for v in (q & 255, q >> 8)))
    m = zasm('src/main.asm', 'main'); sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
    open('build/main.equ', 'w').writelines('%s equ %d\n' % (n.replace('.', '_'), v) for n, v in sy.items() if n not in K and n != 'phase')
    open('build/turn.inc', 'w').write(turning()); turn_ = zasm('src/ov_turn.asm', 'ov_turn'); print('the glass: %d of 2048' % len(turn_)); assert len(turn_) <= UNIT
    menu = zasm('src/ov_menu.asm', 'ov_menu'); print('the menu: %d of 2048' % len(menu)); assert len(menu) <= UNIT
    over = [zasm('src/ov_%s.asm' % n, 'ov_' + n) for n in OVERS]; print('overlays of 6144: ' + '  '.join('%s %d' % (n, len(o)) for n, o in zip(OVERS, over))); assert max(map(len, over)) <= 6144 and len(over[-1]) <= UNIT          # (the menu lies in the last one's third unit, the turning of the glass in its second)
    pl, kern, kn = reel.build({k: sy[k] for k in ('resume', 'joyok', 'r_sdhc', 'r_last', 'fclip', 'fret', 'snd')}, zasm, reels, REELU * 4); rbody = cine.body(kn); assert len(rbody) == 512 * sum(rlen); assert len(pl) <= 2560; print('film player %d of 2560, kernel %d of 16384; %.0f s of film, %.1f MB' % (len(pl), len(kern), sum(n for _, n in reels) * reel.PIC, len(rbody) / 1e6))
    blip = zasm('src/blip.asm', 'blip'); print('the player of the blips: %d bytes' % len(blip))
    eng, dat = m[:0x2000], m[0x5000:]; print('engine %d of 8192, game and drawings %d of %d' % (sy['engineend'] - 0x4000, len(dat), NDATA * UNIT)); assert len(dat) <= NDATA * UNIT
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='TORWAKE', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='TORWAKE.DAT: COPY IT AGAIN', s_eold='TORWAKE.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('LOADU equ %d\nUNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (LOADU, total // 2, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO TORWAKE.DAT'), msg('CARD READ ERROR'), msg('WRONG TORWAKE.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/TORWAKE.VZ', '0x7B00', 'TORWAKE'])
    assert total // 2 < 0x8000, 'TORWAKE.DAT is too long: the film player counts it in 2K units of 16 bits'
    d = bytearray(total * UNIT); d[:8] = b'TORWAKE1'; d[512:512 + len(boot)] = boot
    solid = b''.join(np.packbits(sol_[j:j + 32, i:i + 128].astype(np.uint8), axis=1).tobytes() for sol_ in (sol[0], sol[1], ins[0], ins[1], *dsol, sol[2], sol[3], ins[2], ins[3]) for j in range(0, len(sol_), 32) for i in range(0, W // 4, 128)); assert len(solid) <= (TEXTU - SOLIDU) * UNIT and len(people) == 2 * (ENTS + INENTS)
    for u, v in [(MAINU, eng), (PATU, pat), (DATAU, dat), *((OVERU + 3 * i, o) for i, o in enumerate(over)), (OVERU + 3 * OVERS.index('sound') + 2, menu), (OVERU + 3 * OVERS.index('sound') + 1, turn_), (PEOPLEU, bytes(v for p in people for v in p)), (PEOPLEU + 1, groups2[0]), (PEOPLEU + 2, groups2[1]), (SOLIDU, solid), (TEXTU, texts), (SAVEU, (b'TORWSAVE' + bytes(504)) * 8)] + [(SCRAPU + i, pack(q)) for i, q in enumerate(scr)] + [(filmat[k], b''.join(pack(f) for f in film[k])) for k in film] + [(q, b''.join(pack(f) for f in v)) for q, v in zip(gat, gf)] + [(LANDU, land), (SONGU, M.sectors() + TU.sectors(blip)), (MAPU, zmap), (PLAYU, pl), (KERNU, kern), (REELU, rbody), (LOADU, b''.join(cine.scenes1.loading()))]: d[u * UNIT:u * UNIT + len(v)] = v
    open('release/TORWAKE.DAT', 'wb').write(d); mkzip.make('release/TORWAKE-sd.zip', 'TORWAKE', ['release/TORWAKE.VZ', 'release/TORWAKE.DAT', 'GUIDE.TXT', 'KEEPBOOK.BAT']); print('TORWAKE.DAT %.2f MB, land %d KB' % (len(d) / 1e6, len(land) // 1024))


if __name__ == '__main__': main()
