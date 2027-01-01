"""Is it written down, in the right place and nowhere else, and does it come back in a machine switched on anew?   py tests/saving.py [vzemu lines]   (on a copy of the card in build/t/sd)"""
import sys, shutil; sys.path.insert(0, 'tests'); from ride import *
def state(d): return {k: d[k] for k in ('lifemax', 'restx', 'resty', 'restr', 'warms', 'beaten', 'spared', 'cells', 'logs')} | {k: d[k] for k in ('got_', 'items_', 'opened_')}
os.makedirs('build/t/sd', exist_ok=True); [shutil.copy('release/' + f, 'build/t/sd') for f in ('HIBERNAU.VZ', 'HIBERNAU.DAT')]; whole = open('release/HIBERNAU.DAT', 'rb').read(); shots = []
def on(tag): return VZ(sys.argv[1:], tag, sd='build/t/sd')
def off(z): shots.extend(z.shots); z('quit') if 0 else z.p.stdin.close(); z.p.wait(10); z.pilot.p.kill()
def rest(z, n):
    x, y = REG[1].cradles[n]; z.to(x * 4 - 4, x * 4 + 5, y * 4 - 2, y * 4 + 2, 9, 'a cradle')
    for _ in range(12): d = z.on()
    return d
def go_on(tag): z = on(tag); z.shot('title'); z.tap(F); z('frames 60'); return z, z.on()
def spots(): d = open('build/t/sd/HIBERNAU.DAT', 'rb').read(); assert len(d) == len(whole); return [i for i in range(len(d) // 512) if d[i * 512:i * 512 + 512] != whole[i * 512:i * 512 + 512]]
z = on('save'); d = z.begin((1, 14, 32), 3, 7, ((1, 0),), (0,), ((0, 0), (0, 5), (1, 0))); z.poke(hlife=2); d = rest(z, 0); assert d['hlife'] == d['lifemax']; print('writes:', z('sdwrites').strip()); a = state(d); z.tap(64); z('frames 60'); z.shot('map'); z.tap(D); z('frames 40'); z.shot('carried'); off(z); print('sectors of the file that differ:', spots())
z, d = go_on('save2'); assert state(d) == a, (a, state(d)); print('back, the same:', a); d = rest(z, 1); a2 = state(d); assert a2 != a; off(z); print('differ:', spots())
z, d = go_on('save3'); assert state(d) == a2; z('sdwfail 9'); rest(z, 0); z.shot('fail'); z.on(); off(z)
z, d = go_on('save4'); assert state(d) == a2; print('after a card that would not take it, the last good one'); z('sdwbusy 900000'); a = state(rest(z, 0)); print(z.end()); off(z); z, d = go_on('save5'); assert state(d) == a; print('and a slow card. differ:', spots())
z.p.kill(); z = on('save6'); z.tap(D); z('frames 10'); z.shot('new'); z.tap(F); z('frames 90'); z.shot('opening'); shots += z.shots; subprocess.call([sys.executable, 'tests/sheet.py', 'build/save.png', '5', *shots])
