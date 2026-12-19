"""py tools/walk.py all                       every route in ROUTES (the release test)
py tools/walk.py NAME "TITLE:F JOURNEY:L EVADE GATE:F ..."   -> build/t/NAME.txt, then runs vzemu and checks the route.

Each token is CLIP (wait for it) or CLIP:K (wait for it, then press K two packets into its move window).
K is U D L R F.  CLIP may be followed by @N to press at packet N instead.  A token !CLIP waits for
the clip and takes a screenshot.  The clip table comes from build/build_log.txt (what build.py printed)."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, '..')
VZEMU = r'C:\Users\Owner\Documents\VZonPC\vzemu.exe'
LATE = 0                # promo.py: press this many pictures into a window (as a person would), not 2
KEYS = dict(U='Q', D='A', L='M', R=',', F='SPACE')
CLIP, PKT, LIVES, ITEMS = '$7D90', '$7D94', '$7D97', '$7D99'


def table():
    t = {}
    for ln in open(os.path.join(GAME, 'build', 'build_log.txt')):
        m = re.match(r'\s*(\d+) (\S+)\s+(\d+) pics\s+window (\S+)', ln)
        if m:
            i, name, n, w = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
            win = None if w == '-' else int(w.split('-')[0])
            end = n if w == '-' or w.endswith('end') else int(w.split('-')[1])
            t[name] = (i, n, win, end)
    return t


def title_sec():
    """the clip table is loaded once its first byte (the title's first sector) is in place"""
    with open(os.path.join(GAME, 'release', 'WYRMHLD1.DAT'), 'rb') as f:
        f.seek(512 * 7)        # after the magic and the player's 6 sectors
        return f.read(1)[0]


def script(name, route, extra=''):
    t = table()
    L = ['sdsave off', 'sd release', 'sym build/player.sym', extra or 'sdlat 6000 500', 'sdspi 13', 'vz release/WYRMHOLD.VZ', 'untilmem $4000 %d 2000' % title_sec(), 'frames 20']
    checks = []
    toks = []
    for tok in route.split():               # a clip split in parts (NAME~2 ...): wait for each, the move in the window's part
        bare = tok.lstrip('!')
        clip, _, key = bare.partition(':')
        parts = [clip] + ['%s~%d' % (clip, q) for q in range(2, 9) if '%s~%d' % (clip, q) in t]
        if key and '@' not in key and len(parts) > 1 and t[clip][2] is None:
            toks += [tok.partition(':')[0]] + parts[1:-1] + ['%s:%s' % (parts[-1], key)]
        else:
            toks.append(tok)
    for tok in toks:
        shot = tok.startswith('!')
        tok = tok.lstrip('!')
        clip, _, key = tok.partition(':')
        at = None
        if '@' in key:
            key, at = key.split('@'); at = int(at)
        i, n, win = t[clip][:3]
        L.append('untilmem %s %d 4000' % (CLIP, i))
        L.append('print -- at %s' % clip)
        L.append('peek %s 1' % CLIP)
        checks.append(clip)
        if shot:
            L.append('frames 30')
            L.append('screen build/t/%s_%s.png 1' % (name, clip.lower()))
        if key:
            p = at if at is not None else (win + 2 if not LATE else max(win + 2, min(win + LATE, t[clip][3] - 3)))
            L.append('untilmem %s %d 600' % (PKT, p))
            L.append('down %s' % KEYS[key])
            L.append('frames 6')
            L.append('up %s' % KEYS[key])
            L.append('peek %s 1' % LIVES)
            L.append('peek %s 1' % ITEMS)
    L += ['frames 50', 'peek %s 1' % CLIP, 'snow', 'peekw stalls']
    path = os.path.join(GAME, 'build', 't', name + '.txt')
    open(path, 'w').write('\n'.join(L) + '\n')
    return path, checks, t


def run(name, route, extra=''):
    path, checks, t = script(name, route, extra)
    out = subprocess.run([VZEMU, path], cwd=GAME, capture_output=True, text=True).stdout
    open(os.path.join(GAME, 'build', 't', name + '.log'), 'w').write(out)
    # pair each "-- at CLIP" with the peek that follows it
    lines = out.splitlines()
    got, ok = [], True
    for k, ln in enumerate(lines):
        m = re.search(r'-- at (\S+)', ln)
        if m:
            v = next((int(re.findall(r'[0-9A-Fa-f]{2}\b', x)[-1], 16) for x in lines[k + 1:k + 4] if '7D90' in x.upper()), None)
            want = t[m.group(1)][0]
            got.append('%s%s' % (m.group(1), '' if v == want else '(GOT %s)' % v))
            ok &= v == want
    tail = [x for x in lines[-6:]]
    print(name, 'OK' if ok and len(got) == len(checks) else 'FAIL', ' '.join(got))
    for x in tail:
        print('   ', x)
    return ok


_P = "TITLE:F@5 JOURNEY:L EVADE GATE:F PORTC:U DASH HALL:R THROUGH ARMOURY:D ARM2 GOBLIN"
ALL = "TITLE:F@5 JOURNEY:L EVADE GATE:F PORTC:U DASH HALL:R THROUGH ARMOURY:D ARM2:U TAKE GOBLIN:U BARGAIN TREASURE_S:F " \
      "MIM_WIN KNIGHT_S:F KN_WIN FOUNTAIN:D POISON_R PRINCESS PLEA_K:F FREED RUN:R LEAP:R SAFE GARG_S:D G_BLOCK SNEAK:D STEAL:L " \
      "DODGE LUNGE:F DAWN TITLE"
NONE = "TITLE:F@5 JOURNEY:R STAND GATE:F PORTC:U DASH HALL:R THROUGH ARMOURY:D ARM2 GOBLIN TREASURE:L MIM_ESC KNIGHT:L " \
       "KN_DODGE FOUNTAIN:D POISON:U CURED PRINCESS PLEA:U FREED RUN:U LEAP:U SAFE GARG:L G_DODGE SNEAK:D STEAL:D DODGE LUNGE:F DAWN"
ROUTES = dict(
    items=(ALL, ''),
    none=(NONE, ''),
    chase=(_P + ":R CHASE:U CATCH TREASURE:L MIM_ESC KNIGHT:L KN_DODGE FOUNTAIN PRINCESS PLEA:U FREED RUN:R", ''),
    ruby=(_P + ":U BARGAIN TREASURE:L MIM_ESC KNIGHT:L KN_DODGE FOUNTAIN:D POISON_R PRINCESS PLEA:U", ''),
    deaths1=("TITLE:F@5 JOURNEY:U MAULED JOURNEY:L EVADE GATE SKELKILL GATE:F PORTC CRUSH TITLE", ''),
    deaths2=("TITLE:F@5 JOURNEY:L EVADE GATE:F PORTC:D CRUSH GATE:F PORTC:U DASH HALL SQUASH HALL:R THROUGH ARMOURY CLEAVED TITLE", ''),
    deaths3=(_P + ":R CHASE PIT GOBLIN TREASURE BITTEN TREASURE:L MIM_ESC KNIGHT SLAIN TITLE", ''),
    deaths4=(_P + " TREASURE:L MIM_ESC KNIGHT:L KN_DODGE FOUNTAIN:D POISON POISONED FOUNTAIN PRINCESS PLEA:D ZAPPED PLEA:U FREED "
             "RUN FALL1 RUN:R LEAP FALL2 RUN:R LEAP:R SAFE GARG CLAWED", ''),
    deaths5=(_P + " TREASURE:L MIM_ESC KNIGHT:L KN_DODGE FOUNTAIN PRINCESS PLEA:U FREED RUN:R LEAP:R SAFE GARG:L G_DODGE SNEAK:U WOKEN "
             "SNEAK:D STEAL BURN TITLE", ''),
    deaths6=(_P + " TREASURE:L MIM_ESC KNIGHT:L KN_DODGE FOUNTAIN PRINCESS PLEA:U FREED RUN:R LEAP:R SAFE GARG:L G_DODGE SNEAK:D "
             "STEAL:L DODGE LUNGE EATEN LUNGE:F DAWN", ''),
    ft70500=(ALL, 'sdlat 6000 500\nfieldt 70500'),
    ft71364sc=(ALL, 'sdlat 6000 500\nfieldt 71364\nsdtype sc'),
    frag20=(ALL, 'sdlat 6000 500\nsdfrag 20'),
    vz200=(NONE, 'sdlat 6000 500\nmachine vz200'),
    attract=("TITLE !A_TALE !A_DEMO1 !A_HOWTO !A_DEMO2 !A_ITEMS !A_DEMO3 !A_CREDITS TITLE A_TALE A_DEMO1:F PROLOGUE:F JOURNEY", ''),
)

if __name__ == '__main__':
    if sys.argv[1:] == ['all']:                 # py tools/walk.py all : every route above
        bad = [n for n, (r, e) in ROUTES.items() if not run(n, r, e)]
        print('ALL PASS' if not bad else 'FAILED: ' + ' '.join(bad))
    else:
        run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '')
