"""0.9.18: up the Tooth by its posts, the chest at the top, and down again to the boat; at each post the panel says SPACE: HOOK just when SPACE takes one over.
'bazaar': its three things can be bought, and Halfpenny spoken to.   py tests/hook.py [bazaar]"""
import sys; sys.path[:0] = ['tools', 'tests', '.']
import voyage as V, whole as W
S = V.S; bz = sys.argv[1:] == ['bazaar']; r = W.Run('good'); ok = 0
try:
    r.begin((13, 20), (16, 255), (12, 5), (20, 5), (8 + 43, 0)); r.set(*W.before(3), 'STILL', 'SUN'); r.stayday(); r.way('BOAT'); r.tap('FIRE'); r.sail(0, W.WO.NO['bazaar' if bz else 'tooth']); r.waitfor('land', 40); r.settle(); r.stayday(); assert r.key_() == ('bazaar' if bz else 'tooth')
    if bz:
        r.do('poke $%X 99' % (S + 13))
        for z, cost in (('S2', 5), ('S0', 10), ('S1', 40)):
            a = r.peek(S + 13)[0]; r.way(z); r.run(20); r.do('screen build/t/bz_%s.png 2' % z); r.tap('FIRE'); r.run(20); r.opt(); r.settle(); r.opt(); b = r.peek(S + 13)[0]; print(z, a, '->', b); assert a - b == cost, (z, a, b)
        r.way((128, 116)); r.hold(['UP']); r.run(40); r.hold(()); r.run(6); print('by him', r.g('hx', 2)); r.do('screen build/t/bz_talk.png 2'); r.tap('FIRE'); r.run(20); assert r.g('tkon')[0], 'he says nothing'; r.opt(); print('and he talks'); ok = 1; raise SystemExit
    r.way((168, 27)); print('at the top', r.g('hx', 2)); r.do('screen build/t/tooth_top.png 2'); r.hold(['LEFT']); r.run(40); r.hold(()); r.run(6); print('by the chest', r.g('hx', 2)); r.do('screen build/t/tooth_top.png 2'); r.tap('FIRE'); r.settle(); r.opt(); r.settle(); assert r.has('TOOTH'), 'no gift'; assert r.peek(S + 20)[0] == 6, r.peek(S + 20)
    print('the gift is ours, 6 hearts'); r.way('BOAT'); print('at the boat again', r.g('hx', 2)); ok = 1
except SystemExit: pass
except Exception as e: print('***', type(e).__name__, e)
finally: print(*[e for e in r.ev if 'HOOK' in str(e)], sep='\n'); r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True)
print('all of it done' if ok else 'FAILED'); sys.exit(not ok)
