"""1.0: the rings of the conch.  Every song in five kinds of place: is the picture afterwards just what it would be anyway (nothing of a ring left, Merrin whole again), no snow, how long it takes.   py tests/waves.py"""
import sys, os; sys.path[:0] = ['tools', 'tests']
import devboss as B, devmenu as T, whole as W, voyage as V, areas as AR; from PIL import Image, ImageChops; from concurrent.futures import ThreadPoolExecutor
# (at the Tooth a gull flies about, in the Kiln a crab walks: those may differ)
S = V.S; L = V.SY['land']
def shot(r, n): f = 'build/t/wv_%s.png' % n; r.do('screen %s 1' % f); return Image.open(f).convert('RGB').crop((0, 0, 256, 164)).copy()
def dots(a, b): d = ImageChops.difference(a, b).convert('L'); return sum(1 for v in d.tobytes() if v)
def one(key):
    key, kind = (key.split(':') + ['good'])[:2]
    r = B.Run(); out = []; bad = 0
    try:
        r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS[kind], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r)
        pg, ln = next((p, l) for p, (_, ls) in enumerate(T.P) for l, (_, b) in enumerate(ls) if b[:2] == (T.dev.AREA, AR.BY[key].no))
        for _ in range(pg): r.tap('RIGHT'); r.run(12)
        for _ in range(ln): r.tap('DOWN'); r.run(12)
        r.tap('FIRE'); r.waitfor('land'); r.settle(); r.set('SWORD', 'CONCH', 'HOME', 'STILL', 'SUN'); r.do('poke $%X 0' % L['muson'], 'poke $%X 0' % (S + 18)); r.run(150); r.do('snap a')
        def play(song):
            r.down = set(); r.run(4); r.tap('CONCH', 6); r.run(12); r.tap(song, 6); n = 0; t = r.t; rings = 0
            while n < 150:
                r.run(2); n += 1; w = r.where() == 'land' and r.g('waves')[0]; rings |= bool(w)
                if rings and not w: break
            return bool(rings), (r.t - t) / 50
        def quiet(): r.settle(); r.do('poke $%X 0' % L['muson'], 'poke $%X 0' % (S + 18)); r.run(200); r.do('poke $%X 0' % (S + 18), 'poke $%X 0' % (S + 19))
        quiet(); r.do('snap a'); inside = AR.BY[key].inside; first = shot(r, key + kind + '_0')
        for song in ('UP', 'LEFT', 'RIGHT', 'DOWN'):
            if song == 'LEFT' and inside: continue                          # (no sun in here)
            for sound in (1, 0):
                r.do('restore a', 'poke $%X %d' % (L['muson'], sound)); st = r.peek(S + 8, 3); rings, took = play(song); quiet(); mid = shot(r, key + song + '_1'); st1 = r.peek(S + 8, 3)
                if song in ('UP', 'LEFT') and st1 != st: r.do('poke $%X %d' % (L['muson'], sound)); play(song); quiet()                # and back
                b = shot(r, key + song + '_2'); d = dots(first, b) if song != 'DOWN' else 0; snow = ' '.join(r.do('snow')); turned = dots(first, mid); q = r.g('pose')[0]
                good = {'UP': st1[1] != st[1] or key[:-1] in ('kiln', 'ebb', 'pipes'), 'LEFT': st1[2] != st[2], 'RIGHT': st1 == st, 'DOWN': r.key_() == 'callow'}[song]
                ok = rings and q == 0 and 'snow: 0' in snow and d <= dict(tooth=1300, kiln1=300).get(key, 0) and good; bad += not ok; out.append('%-8s %-5s %-5s sound %d  %.1f s  changed %5d dots, and back again %d are wrong%s' % (key, kind, song, sound, took, turned, d, '' if ok else '  *** WRONG %s %s %s %s' % (rings, q, snow, (st, st1))))
        return bad, out
    except Exception as e: return 1, out + ['*** %s %s %s' % (key, type(e).__name__, str(e)[-300:])]
    finally: r.p.kill()
if __name__ == '__main__':
    n = 0
    with ThreadPoolExecutor(4) as ex:
        for b, o in ex.map(one, sys.argv[1:] or ['tamber', 'callow', 'stair1', 'kiln1', 'brothers', 'tooth', 'little:vz200', 'pipes1:vz200', 'callow:vz200', 'stair1:vz200']): n += b; print(*o, sep='\n', flush=True)
    sys.exit(n > 0)
