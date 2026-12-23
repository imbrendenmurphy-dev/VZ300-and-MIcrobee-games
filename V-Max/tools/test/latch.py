"""py tools/test/latch.py [release build]   every write to the latch on every page: any that would leave the graphics mode is a flash of text on the screen"""
import collections, re, subprocess, sys; sys.path.insert(0, 'tools/test')
from boot import BOOT
from concurrent.futures import ThreadPoolExecutor
REL, SY = (sys.argv[1:3] + ['release', 'build'])[:2] if len(sys.argv) > 2 else ('release', 'build')
HEAD = ['sdsave off', 'sd ' + REL] + ['sym %s/%s.sym' % (SY, x) for x in ('crew', 'extra', 'fe', 'film', 'glide')] + ['sdlat 6000 500', 'crash', 'vz %s/VMAX.VZ' % REL] + BOOT + ['frames 60']
END = ['poke pdist $00', 'poke pdist+1 $3C', 'poke lap 3', 'frames 250']
GO = ['tap RETURN 6', 'frames 60'] * 3 + ['frames 300', 'down Q', 'frames 100']
J = {
 'records': ['tap M 6', 'frames 30', 'tap RETURN 6', 'frames 100', 'tap RETURN 6', 'frames 60', 'tap RETURN 6', 'frames 60', 'tap RETURN 6', 'frames 120', 'tap RETURN 6', 'frames 100', 'tap R 6', 'frames 100'],
 'race': GO + END + ['up Q'] + ['tap RETURN 6', 'frames 60'] * 6 + ['tap R 6', 'frames 120', 'tap R 6', 'frames 100'],
 'champ': ['tap , 6', 'frames 30'] + GO + END + ['up Q'] + ['tap RETURN 6', 'frames 80'] * 8 + ['frames 200', 'tap R 6', 'frames 120', 'tap R 6', 'frames 100'],
 'trial': ['tap , 6', 'frames 20', 'tap , 6', 'frames 30'] + GO + END + ['tap R 6', 'up Q', 'frames 120'] + ['tap RETURN 6', 'frames 60'] * 5 + ['tap R 6', 'frames 120'],
 'idle': ['poke idles 1', 'poke idlebars 15', 'until demo_race 600', 'frames 200', 'down S', 'frames 6', 'up S', 'until title_page 300', 'frames 60', 'poke idles 3', 'poke idlebars 15', 'until recs_for 600', 'until title_page 3000', 'frames 60', 'poke idles 4', 'poke idlebars 15', 'until ktail 600', 'frames 60', 'tap RETURN 6', 'until title_page 300', 'frames 100'],
}
def go(n):
    fn = 'build/latch_%s.txt' % n; open(fn, 'w').write('\n'.join(HEAD + ['watch $6800 $6FFF'] + J[n]) + '\n')
    p = subprocess.Popen(['../../VZonPC/vzemu.exe', fn], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); k = 0; bad = collections.Counter(); first = []; smp = []
    for l in p.stdout:
        m = re.search(r'(?:=|<-|:=)\s*\$?([0-9A-F]{2})\b', l)
        if not m: continue
        k += 1
        if k < 3: smp.append(l.strip())
        if not int(m[1], 16) & 8:
            bad[m[1]] += 1
            if len(first) < 3: first.append(l.strip())
    return n, p.wait(), k, sum(bad.values()), first, smp
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex:
        for n, rc, k, b, f, s in ex.map(go, J): print('%-8s rc %d, %d writes, out of graphics mode: %d %s' % (n, rc, k, b, f), '' if k else 'NOTHING LOGGED')
