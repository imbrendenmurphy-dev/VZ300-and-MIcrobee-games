"""Every place one can walk about in: how it is painted, who is there, what they say and do, where its doors lead.
The first six are here; the others in isles_a.py ... (islands) and dungeon.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, land as L, story as ST
AREAS = []; BY = {}
class Area:
    """people: (drawing or None, rules).  chests: (flag, rules).  spots: (18 letters, rules).  doors: (condition, area, (x, y), tide 0 1 2=as it is 3=as it was outside, words if locked).
    who(state, night) -> [(what, x, y[, condition])]; what: a number of people from 1, 'C0' a chest, BRAM POST CRAB GULL, 'O0' the pack's own.  put(state) -> where one is put"""
    def __init__(s, key, title, paint, who, put, states=('LOW', 'HIGH'), nights=True, inside=False, dark=False, day=None, night=None, people=(), chests=(), spots=(), doors=(), conch=(), come=(), skin=None, code=None, draws=(), wind=(0, 0, 0, 0), proof=(), equ=None):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.no = len(AREAS); AREAS.append(s); BY[key] = s; assert len(title) <= 13, title
        for rs in [r for _, r in (*people, *chests, *spots)] + [conch, come]:                                # its flags, so that everybody may ask for them
            for _, _, deeds in rs:
                for q in deeds.split(';'):
                    k, *v = q.split() or ['']; [ST.flag(f) for f in (v if k == 'set' else v[:1] if k == 'gift' else ())]
        s.keys = ['%s_%s_%s' % (key, n, w) for n in ('day', 'night') for w in ('low', 'high')] if nights else ['%s_low' % key, '%s_high' % key]
    def painting(s, st): return s.paint(st == 0)
    def whos(s, st, night):
        o = []
        for q in s.who(st, night):
            w, x, y = q[:3]; c = ST.cond(q[3])[0] if len(q) > 3 else 120; assert 0 < x < 255 and 0 < y < 223 and x % 2 == 0, (s.key, q)
            o.append((w if isinstance(w, int) else dict(CRAB=16, GULL=17, BRAM=14, POST=15).get(w) or (7 + 1 + int(w[1:]) if w[0] == 'C' else 21 + int(w[1:])), x, y, c))
        return o
[ST.flag(f) for f in 'HOMETOLD TOMSAID WHASK'.split()]
def low(st): return st == 0
def crabs(st, night, *a): return [('CRAB', x, y) for x, y in a] if not night else []
# ---------------------------------------------------------------- 0 Callow
NAN = [('LIT !MAP LETTER', "THERE YOU ARE. TAKE HIS MAP. IT WAS UNDER THE PIE DISH ALL THE TIME.", 'gift MAP GMAP t_map'), ('M1 !HOMETOLD', "A SEASHELL WITH A WAY HOME IN IT! HE COULD NEVER FIND HIS OWN SLIPPERS.", 'set HOMETOLD'), ('TOM', 't_nan8', ''), ('LETTER', 't_nan7', ''), ('LIT !MAP !LETTER', 't_nan5m', 'gift MAP GMAP t_map'), ('LIT', 't_nan5', ''), ('LENS', 't_nan4', ''), ('SWORD', 't_nan3', ''), ('CONCH', 't_nan2', ''), ('', 't_nan1', 'gift CONCH GCONCH t_conch')]
TUP = [('!TUPSAID', "TUPPENCE, YOUR KINGFISHER. SHE FELL DOWN THE CHIMNEY IN A GALE, NO BIGGER THAN A TUPPENNY BIT, AND STAYED.|A HALCYON, GRANDAD SAID. WHERE HER KIND NESTS, THE SEA LIES STILL. SHE NESTS IN YOUR OTHER BOOT.|SHE ALWAYS KNOWS THE WAY. AT SEA SHE FLIES AHEAD, AND LEADS YOU WHERE YOU ARE NEEDED.", 'set TUPSAID;keep'),
       ('ENDED', "PIP. SHE HAS LAID AN EGG IN YOUR OTHER BOOT. THE SEA IS VERY STILL.", ''), ('EBB', "SHE LOOKS AT WHERE THE SEA WAS. THEN AT YOU, AS IF YOU HAD IT IN YOUR POCKET.", ''), ('M5', "PIP! FIVE KNOTS. SHE FLIES ROUND YOUR HEAD ONCE FOR EACH, AND LOSES COUNT, AND STARTS AGAIN.", ''), ('M3', "SHE SNIFFS YOUR COAT. LAMP OIL, AND THORNS. SHE SITS A LITTLE CLOSER ALL THE SAME.", ''),
       ('M1', "YOU TELL HER ABOUT THE STAIR. SHE PUFFS HERSELF UP TO TWICE HER SIZE. SHE IS STILL QUITE SMALL.", ''), ('TOM', "OLD TOM WINKED AT HER. SHE HAS TOLD EVERY GULL ON THE ROCK.", ''),
       ('MAP', "PIP! SHE TAPS THE MAP WITH HER BEAK. C OPENS IT. THE BIRD ON IT IS WHERE SHE WANTS TO GO.", ''),
       ('SWORD', "PIP! SHE HOPS TOWARDS THE BOAT, AND BACK, AND TOWARDS THE BOAT.", ''), ('', "PIP. SHE LOOKS AT NAN'S WINDOW. NAN IS UP, AND SO IS BREAKFAST.", '')]
BRANN = [('ROD', 't_br5', ''), ('LIT', 't_br4', 'gift ROD GROD t_rod'), ('NIGHT', 't_br3', ''), ('!HIGH', 't_br2', ''), ('', 't_br1', '')]
CAL = dict(NAN=NAN, BRANN=BRANN)
Area('callow', 'CALLOW', L.callow, lambda st, n: [(1, 100, 106), (2, 184, 124), (3, 158, 126)] + [('C0', 64, 200)] * low(st), lambda st: (212, 131), day='callow', night='lull',
     people=[('NAN', NAN), ('BRANN', BRANN), ('TUP', TUP)], chests=[('SWORD', [('SWORD', 't_empty', ''), ('', None, 'gift SWORD GSWORD t_sword')])], come=[('!CONCH', 't_begin', '')], conch=[('M5 !EBB', None, 'set EBB;tide 0;film ebb t_ebbout')], doors=[('EBB', 'ebb1', (24, 116), 0, None)], code='callow', draws=['LAMPA', 'LAMPB'],
     spots=[('SPACE: GO IN', [('!LIT !NIGHT', 't_nosleep', ''), ('!LIT', 't_lampfirst', ''), ('NIGHT', 't_sleep', 'sleep'), ('', 't_nap', 'sleep')]),
            ('SPACE: THE LAMP', [('LAMPSEEN', None, 'look'), ('!LENS', 't_noglass', ''), ('', None, 'own makenight;set LIT;set LAMPSEEN;film lamp t_lit')])],
     proof=[('BOAT', 'HOUSE', 'LAMP', (100, 106), (184, 124)), ('low', (64, 200), 'D0'), ('high', '!', (64, 200))])
Area('gull', 'GULL ROCK', L.gull, lambda st, n: [] if n else [('GULL', 100, 126), ('GULL', 146, 150), ('CRAB', 108, 192), ('CRAB', 78, 140)] + [('CRAB', 190, 140)] * low(st), lambda st: (72, 185),
     doors=[('', 'cave', (128, 192), 0, None)], proof=[('BOAT',), ('low', 'D0')])
Area('cave', 'THE CAVE', lambda lo: L.cave(not lo), lambda st, n: [('CRAB', 110, 134), ('CRAB', 146, 146), ('C0', 128, 46)], lambda st: (128, 192) if st == 0 else (128, 166), nights=False, inside=True,
     chests=[('LENS', [('LENS', 't_empty', ''), ('', None, 'own makenight;gift LENS LENS t_glass')])], doors=[('', 'gull', (186, 108), 0, None)], draws=['LENS'], proof=[('low', 'D0'), ('high', (128, 46)), ('low', '!', (128, 46))])
TOMR = [('TOM WHASK !TOMSAID', "DO I STILL DANCE. DO I STILL ... WHO IS ASKING?|HER?|TELL HER YES. TELL HER ... NO. JUST YES.", 'set TOMSAID;keep'), ('EBB', "SO THE SEA IS OUT. I CAN SEE MY FEET. THERE THEY ARE. HELLO.", ''), ('M5', "FIVE TIED. AND STILL SHE PULLS. THERE IS ONE MORE, CHILD. HE PUT HIS HOUSE ON IT.", ''), ('TOM', 't_tom2', ''), ('', 't_tom1', '')]
Area('tom', 'OLD TOM', L.tom, lambda st, n: [(1, 214, 110), (2, 232, 113, 'TOM')] + [('C0', 172, 44)] * low(st), lambda st: (44, 116),
     people=[(None, TOMR), ('TOM', TOMR)], chests=[('TOMCHEST', [('TOMCHEST', 't_empty', ''), ('', None, 'pearls 10;gift TOMCHEST PEARL t_pearls')])],
     conch=[('NIGHT LETTER !TOM', None, 'set TOM;film tom t_tomwake')], proof=[('BOAT', 'FISH', (214, 110)), ('low', (172, 44)), ('high', '!', (172, 44))])
PELL = [('STAMP', 't_pell5', ''), ('LETTER !P20', 't_pell4', 'say t_poor'), ('LETTER', 't_pell4', 'pearls -20;heart;gift STAMP GSTAMP t_stamp'), ('PEN', 't_pell3', 'gift LETTER GLETTER t_letter'), ('ASKED', 't_pell2', ''), ('LIT', [['SAW YOUR LAMP LAST NIGHT. I', 'COULD SORT BY IT. THERE WAS', 'ONLY THE ONE LETTER. STILL.']] + ST.SAID['t_pell1'], 'set ASKED;keep'), ('', 't_pell1', 'set ASKED;keep')]
Area('post', 'THE LAST POST', L.post, lambda st, n: [(1, 118, 92), (2, 138, 106)] + ([('C0', 84, 204)] + crabs(st, n, (100, 180), (104, 160))) * low(st), lambda st: (208, 118), day='post',
     people=[('PELL', PELL), ('CAT', [('', 't_cat', '')])], chests=[('POSTCHEST', [('POSTCHEST', 't_empty', ''), ('', None, 'pearls 10;gift POSTCHEST PEARL t_pearls')])], proof=[('BOAT', 'FISH', (118, 92)), ('low', (84, 204)), ('high', '!', (84, 204))])
HOB = [('PEN', 't_hob3', ''), ('ASKED', 't_hob2', 'set HOB'), ('', 't_hob1', '')]; NOB = [('PEN', 't_nob4', ''), ('ASKED BAG', 't_nob3', 'nobag;gift PEN GPEN t_pen;again'), ('ASKED', 't_nob2', 'set NOB'), ('', 't_nob1', '')]
for _f in ('TOMCHEST', 'POSTCHEST'): ST.flag(_f)
Area('brothers', 'THE BROTHERS', L.brothers, lambda st, n: [(1, 84, 92, '!PEN'), (1, 160, 92, 'PEN'), (2, 176, 92)] + crabs(st, n, (116, 200), (150, 206)) * low(st), lambda st: (48, 129), day='post',
     people=[('HOB', HOB), ('NOB', NOB)], proof=[('BOAT', 'FISH', (84, 92)), ('low', (176, 92), (160, 92)), ('high', '!', (176, 92))])
# ---------------------------------------------------------------- the paintings, in the order they lie on the card
def finish():
    global PAINT
    for a in AREAS:                                                                     # who goes down into a dungeon comes in where its room says
        a.doors = [(c, to, BY[to].put(0) if BY[to].equ and to.endswith('1') and not a.equ else at, t, w) for c, to, at, t, w in a.doors]
    n = 0; L.PAINT = PAINT = []
    for a in AREAS:
        a.first = n; n += len(a.keys)
        for i, k in enumerate(a.keys): PAINT.append((k, lambda a=a, i=i: (L.night(a.painting(i & 1)) if i > 1 else a.painting(i & 1))))
def reach(c, start, heavy=False, extra=()):
    """the places one can walk to, two dots at a time, as src/land.asm has it.  c: Paint.cells()"""
    ok = lambda x, y: all((lambda v: v == 0 or v >= 16 or v == 3 and heavy)(c[(y - 1) >> 2, q >> 2]) for q in (x - 4, x + 3)); todo = [p for p in (start, *extra) if ok(*p)]; assert ok(*start), start; seen = set(todo)
    while todo:
        x, y = todo.pop()
        for p in ((x - 2, y), (x + 2, y), (x, y - 1), (x, y + 1)):
            if 6 <= p[0] < 250 and 4 <= p[1] < 220 and p not in seen and ok(*p): seen.add(p); todo.append(p)
    return seen
def check(a, st, p):
    """can one get from where one is put to all that its proof names?  ('low' or 'high' first: only then; '!': must not)"""
    c = p.cells(); s = None
    for w in a.proof:
        w = list(w); want = True; heavy = False
        if w[0] in ('low', 'high'):
            if (w.pop(0) == 'high') != bool(st): continue
        if w[0] == 'heavy': w.pop(0); heavy = True
        if w[0] == '!': w.pop(0); want = False
        fr = a.put(st)
        if w[0] == 'from': fr = w[1]; w = w[2:]
        s = reach(c, fr, heavy)
        for q in w:
            got = any(c[(y - 1) >> 2, x >> 2] == L.Z[q] for x, y in s) if isinstance(q, str) else any((q[0] + d, q[1] + e) in s for d in range(-14, 15, 2) for e in range(-12, 13)); assert got == want, (a.key, 'high' if st else 'low', q, 'cannot be reached' if want else 'can be reached')
    if s is None: reach(c, a.put(st))
import importlib
for _m in ('isles_a', 'isles_b', 'dungeon', 'ebb'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + '.py')): importlib.import_module(_m)  
finish(); ST.flag('SAWLIGHT')
def found():
    """for every place of the chart: the flags that are up once nothing is left to find there, in its dungeon neither (tools/dev.py, place, says whose that is)"""
    import dev, world as WO
    o = [[] for _ in WO.PLACES]
    for a in AREAS:
        for rs in [r for _, r in (*a.people, *a.chests, *a.spots)] + [a.conch]:
            for _, _, deeds in rs:
                ds = [q.split() for q in deeds.split(';') if q.strip()]; good = any(d[0] in ('heart', 'gift', 'film', 'tide', 'song') or d[0] == 'pearls' and int(d[1]) > 0 for d in ds)
                o[dev.place(a.no)] += [f for d in ds if good and d[0] in ('set', 'gift') for f in (d[1:] if d[0] == 'set' else d[1:2])]
    return [sorted({ST.FLAGS.index(f) for f in q}) for q in o]
