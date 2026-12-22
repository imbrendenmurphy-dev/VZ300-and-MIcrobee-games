"""Writes test/finds_*.txt: search one fitting of each kind with the real search code."""
import io, contextlib, runpy
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('tools/gen.py')
R, loot = g['rooms'], g['loot']
H = ['crash', 'sym build\\game.sym', 'disk A: outputs\\BLACKOUT.DS8', 'boot', 'until mus_play 4000']
def first(pred):
    for i, rm in enumerate(R):
        for rc in rm.searchables():
            if pred(loot[i].get(rc, 0)): return i, rc
def stand(r, c): return ['poke sleep_t $FF', 'poke sleep_t+1 $7F', 'poke wstate 0', f'poke wy {(r + 1) * 12 - 24}', f'poke wx {c * 4 - 4}', 'fields 4']
def go(i): return [f'poke dbg_r {i}', f'poke dbg_side {0 if R[i].doors[0] is not None else 1}', 'pc dbg_room', 'until loop 900', 'fields 60']
S = ['down Q', 'fields 160', 'up Q', 'fields 6']
def w(name, L): open(f'test/finds_{name}.txt', 'w').write('\n'.join(H + L) + '\n')
i, rc = first(lambda x: x == 1)
w('time', go(i) + stand(*rc) + ['poke clk_h 6', 'poke clk_m 57'] + S + ['peek clk_h 2', 'screen test\\f_time.png 1 colour'])
i, rc = first(lambda x: x == 2)
w('pulse', go(i) + stand(*rc) + S + ['peek n_pulse 1', 'screen test\\f_pulse.png 1 colour', 'poke sleep_t 0', 'poke sleep_t+1 0', 'poke grace 0', 'fields 30',
             'down E', 'fields 8', 'up E', 'peek n_pulse 1', 'peek sleep_t 2', 'screen test\\f_pulse2.png 1 colour', 'fields 320', 'peek sleep_t 2'])
i, rc = first(lambda x: 8 <= x < 0x20)
w('log', go(i) + stand(*rc) + ['down Q', 'fields 160', 'up Q', 'seconds 2', 'screen test\\f_log.png 1 both', 'down SPACE', 'fields 10', 'up SPACE', 'until loop 900', 'fields 20',
           'peek logs_got 3', 'peek gmode 1', 'screen test\\f_log2.png 1 colour'])
i, rc = first(lambda x: x == 0)
w('intel', go(i) + stand(*rc) + S + ['peek intel 1', 'screen test\\f_intel.png 1 colour'])
w('fix', go(i) + stand(*rc) + ['poke intel 7'] + S + ['peek intel 1', 'peek located 3', 'screen test\\f_fix.png 1 colour', 'down W', 'fields 20', 'up W', 'seconds 3', 'screen test\\f_fixmap.png 1 colour'])
