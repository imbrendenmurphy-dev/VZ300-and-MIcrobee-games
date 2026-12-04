"""playthrough.py - play JADEFALL from the title to the credits, in ubemu.

The route is a list of steps: mostly waypoints (room, x, y and the state Kit
should be in) for bot.py's planner, which finds the keys and never keeps a
death; some steps are actions (pull a lever, check a deliberate death and the
respawn, quit and CONTINUE from the camp save).

Progress is kept in tests/out/pt_progress.json: a rerun replays the inputs of
the steps already done (deterministic) and carries on, so the route can be
built up a few rooms at a time.  "fresh" as an argument starts again.

  py tests/playthrough.py [fresh]       writes tests/out/playthrough.ube
  ubemu.exe tests/out/playthrough.ube   replays every kept input (no search)
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot
from bot import to, in_room, then, grab

G, A, C, R, S = 0, 1, 2, 3, 4
OUT = os.path.join(bot.ROOT, 'tests', 'out')
PROG = os.path.join(OUT, 'pt_progress.json')


def shot(b, name):
    b.cmd('screen tests/out/pt_%s.png 1' % name)


def act_start(b):
    for _ in range(3):
        b.do('tap SPACE 3; frames 60')
    b.do('frames 100')
    s = b.state()
    assert s.room == 1 and s.state == 0, s
    return s


def act_hold(combo, frames):
    def f(b):
        return b.hold(combo, frames)
    return f


def act_map_quit_continue(b):
    """the map from the pause menu, then quit to the title and CONTINUE: the camp save"""
    before = b.state()
    b.do('tap RETURN 3; frames 20; tap W 5; frames 80')
    shot(b, 'map')
    b.do('tap SPACE 3; frames 40')
    b.do('tap RETURN 3; frames 20; tap X 5; frames 100')
    shot(b, 'title_after_quit')
    b.do('tap SPACE 3; frames 250')
    s = b.dismiss_pages()
    print('    before quit', before, ' after continue', s)
    assert s.room == before.room and s.stones == before.stones and s.state == 0, s
    return s


def act_die_here(keys, frames=120):
    """a deliberate death: hold keys until Kit dies, then check the fall, the respawn
    where he came into the room, standing, and still alive 3 s later"""
    def f(b):
        s0 = b.state()
        b.cmd('snap before_death')
        for k in keys: b.cmd('down ' + bot.KEYS[k], log=True)
        for _ in range(frames // 2):
            s = b.do('frames 2')
            if s.state == 5: break
        for k in keys: b.cmd('up ' + bot.KEYS[k], log=True)
        assert s.state == 5, 'did not die: %s' % s
        shot(b, 'deliberate_death')
        s = b.do('frames 90')
        s1 = b.do('frames 160')
        print('    died at', s, '-> respawned', s1)
        assert s1.deaths == s0.deaths + 1, s1
        assert s1.room == s0.room and s1.state in (0, 2), s1
        return s1
    f.__name__ = 'act_die'
    return f


def act_ending(b):
    """walk into the valley: the ending walk, the tally, the cast, the credits, the title"""
    s = b.hold('R', 60)
    for k in range(30):
        s = b.do('frames 50')
        if s.ending or b.pc().startswith('game_ending'): break
    b.do('frames 150')
    shot(b, 'ending')
    for i in range(4):
        b.do('tap SPACE 3; frames 120')
        shot(b, 'credits%d' % i)
    b.do('frames 100')
    shot(b, 'after_ending')
    return b.state()


def act_cart(board_key, hop_key, onto, off):
    """ride a mine cart over the spikes: hop on when it comes by, hop off at the far end"""
    K = {'L': 'O', 'R': 'P'}
    def f(b):
        hop = lambda k, w, n: 'frames %d; down %s; down SPACE; frames 6; up SPACE; frames %d; up %s; frames 10' % (w, K[k], n, K[k])
        b.first_that([hop(board_key, w, 8) + '; frames 40' for w in range(0, 400, 3)], lambda s: s.on and s.state == 0 and onto(s))
        return b.first_that([hop(hop_key, w, n) for w in range(0, 240, 3) for n in (8, 20)], lambda s: s.state == 0 and not s.on and off(s))
    f.__name__ = 'act_cart'
    return f


MINE = {}


def act_mark_mine(b):
    s = b.state()
    MINE['t0'] = s.treasures
    return s


def act_count_mine(b):
    """the Roost gem, the Workings coin, the Ore Shaft gem, the Tunnel idol and the vault's
    gem, idol and mask: 7 treasures (page 5 is checked by the journal flag)"""
    s = b.state()
    t0 = MINE.get('t0', 0)
    print('    mine treasures', s.treasures - t0, 'of 7')
    assert s.treasures - t0 >= 6, s     # (a cart can carry Kit clean over the Tunnel idol: it's on the way back)
    return s


def step(name, goal, **kw):
    return (name, goal, kw)


ROUTE = [
    step('start', act_start),
    # ---- THE LANDING: the first page, up the ladder to the canopy
    step('page 1', to(1, 60, 48)),
    step('ladder foot', to(1, 62, 48, tol=1)),
    step('climb to canopy', to(10, 62, 32, tol=4, ytol=3, states=(G, C), via=(62, -10))),
    # ---- CANOPY WALK -> THE HIGH NEST: the first sun stone
    step('high nest', to(11, 8, 32, tol=6, via=(130, 32))),
    step('sun stone 1', to(11, 76, 16, tol=4)),
    # ---- STRANGLER FIG: down the ladder at the right to Crocodile Crossing
    step('strangler fig', to(12, 100, 52, tol=6, via=(130, 40))),
    step('fig ladder', to(12, 126, 52, tol=2, states=(G, C))),
    step('down to crossing', to(3, 120, 40, tol=6, via=(126, 60))),
    # ---- THE OLD BRIDGE (it gives way) to its camp
    step('old bridge', to(4, 6, 40, tol=6, via=(130, 40))),
    step('bridge camp', to(4, 118, 40, tol=4)),
    # ---- THUNDER FALLS: over the pool to the far bank, behind the falls
    step('thunder falls', to(5, 6, 40, tol=6, via=(130, 40))),
    step('far bank', to(5, 112, 44, tol=8)),
    step('behind the falls', to(21, 8, 44, tol=6, via=(130, 44))),
    # ---- BEHIND THE FALLS: page 2, the lantern, camp; quit and CONTINUE
    step('page 2', to(21, 50, 44, tol=3)),
    step('lantern, then camp', then(11, to(21, 84, 32, tol=4, states=(G, A)), to(21, 20, 44, tol=3)), depth=16),
    step('map, quit, continue', act_map_quit_continue),
    # ---- THE OLD MINE (the side region through the Bat Roost), there and back
    step('before the mine', act_mark_mine),
    step('bat roost', to(22, 8, 32, tol=6, via=(130, 32)), depth=14),
    step('roost gem, old workings', then(12, to(22, 116, 28, tol=4, ytol=4, states=(G, A)), to(50, 8, 32, tol=6, via=(130, 32))), depth=18, beam=8, timed=True),
    step('workings coin, lower floor', grab(to(50, 64, 20, tol=4, ytol=6, states=(G, A)), to(50, 112, 48, tol=6)), depth=18, beam=8, timed=True),
    step('ore shaft', to(51, 118, 44, tol=4, states=(G, C), via=(118, 70)), depth=14),
    step('ore gem', grab(to(51, 12, 40, tol=4, ytol=4, states=(G, A)), to(51, 118, 44, tol=4, states=(G, C))), depth=20, beam=8, timed=True),
    step('cart tunnel camp', to(52, 10, 44, tol=4, via=(130, 44)), depth=14),
    step('cart tunnel edge', to(52, 24, 44, tol=2)),
    step('ride the cart', act_cart('R', 'R', lambda s: s.x > 50, lambda s: s.room == 52 and s.x >= 104)),
    step('tunnel idol, flooded seam', to(53, 8, 44, tol=6, via=(130, 44)), depth=14, timed=True),
    step('seam ladder', to(54, 90, 48, tol=6, states=(G, C), via=(90, -10)), depth=20, beam=8, timed=True),
    step('vault ledge', to(54, 76, 36, tol=2), depth=12),
    step('page 5', to(54, 54, 24, tol=4, ytol=4, states=(G, A)), depth=16, beam=8, timed=True),
    step('vault idol', grab(to(54, 92, 36, tol=4, ytol=4, states=(G, A)), to(54, 90, 36, tol=8, ytol=6, states=(G, A))), depth=16, beam=8, timed=True),
    step('vault gem', grab(to(54, 20, 36, tol=4, ytol=4, states=(G, A)), to(54, 24, 36, tol=10, ytol=14, states=(G, A))), depth=18, beam=8, timed=True),
    step('vault mask', to(54, 104, 44, tol=4, ytol=4, states=(G, A)), depth=18, beam=8, timed=True),
    step('mine treasures counted', act_count_mine),
    step('back down to the seam', to(53, 20, 44, tol=8, via=(90, 70)), depth=20, beam=8, timed=True),
    step('back to the tunnel', to(52, 116, 44, tol=2, via=(-10, 44)), depth=16, timed=True),
    step('the far end of the rails', to(52, 106, 44, tol=3), depth=16, timed=True),
    step('ride back', act_cart('L', 'L', lambda s: s.x < 76, lambda s: s.room == 52 and s.x <= 22)),
    step('back to the ore shaft', to(51, 118, 44, tol=4, states=(G, C), via=(-10, 44)), depth=14, timed=True),
    step('up to the workings', to(50, 112, 48, tol=6, via=(118, -10)), depth=20, beam=8, timed=True),
    step('back to the roost', to(22, 120, 40, tol=10, ytol=10, via=(-10, 40)), depth=20, beam=8, timed=True),
    step('back behind the falls', to(21, 120, 32, tol=12, ytol=12, via=(-10, 40)), depth=20, beam=8, timed=True),    # ---- down the ladder into THE SHAFT, down through the floor to the river
    step('shaft ladder', to(21, 110, 48, tol=2, ytol=6, states=(C,)), timed=True),
    step('the shaft', to(23, 112, 40, tol=6, states=(G,), via=(110, 70))),
    step('page 3', to(24, 36, 20, tol=4, ytol=4, states=(G, A), via=(60, 70)), depth=14),
    step('river camp', to(24, 120, 32, tol=4), depth=14),
    # ---- CRYSTAL GROTTO: the second sun stone
    step('crystal grotto', to(25, 8, 32, tol=6, via=(130, 28))),
    step('sun stone 2', to(25, 52, 18, tol=4, ytol=4, states=(G, A)), depth=12),
    step('pit rim', to(25, 60, 32, tol=3), depth=12),
    step('grotto ledge', to(25, 86, 28, tol=6), depth=14, beam=10, timed=True),
    step('roots of the temple', to(27, 8, 32, tol=6, via=(130, 28)), depth=14, beam=10, timed=True),
    step('into the spikes on purpose', act_die_here('R')),
    step('roots, far side', to(27, 120, 32, tol=6), depth=18, beam=10, timed=True),
    # ---- THE SUNKEN DOOR: the lever opens the gate
    step('sunken door', to(30, 8, 32, tol=6, via=(130, 28))),
    step('lever, then gate', then(20, to(30, 40, 48, tol=3), to(31, 8, 44, tol=6, via=(130, 40))), depth=16),
    # ---- HALL OF FACES: the grapnel
    step('grapnel', to(31, 76, 44, tol=4, states=(G, A)), depth=14),
    step('drowned steps', to(33, 8, 44, tol=6, via=(130, 40)), depth=16),
    # ---- THE DROWNED STEPS: the grapnel rings over the spikes, the third stone
    step('rings to the ladder', to(33, 98, 44, tol=4, ytol=8, states=(G, C)), depth=20, beam=8),
    step('sun stone 3', to(33, 116, 20, tol=4, ytol=4, states=(G, A)), depth=16, beam=8),
    # ---- THE GREAT STAIR: page 4, up to the Sun Dial
    step('great stair', to(35, 88, 36, tol=8, via=(98, -10)), depth=16),
    step('page 4', to(35, 66, 32, tol=4, ytol=4, states=(G, A)), depth=14, beam=10, timed=True),
    step('to the sun dial', to(34, 30, 36, tol=8, via=(18, -10)), depth=16, beam=8),
    # ---- THE SUN DIAL wakes; THE JADE SUN: the mask, the boulder; the valley
    step('wake the dial, through the gate', then(30, to(34, 64, 36, tol=4), to(36, 8, 36, tol=6, via=(130, 36))), depth=16),
    step('the jade sun', then(40, to(36, 64, 36, tol=4, ytol=6, states=(G, A)), to(40, 20, 36, tol=12, ytol=12, states=(G, A), via=(130, 36))), depth=16, beam=8),
    step('the ending', act_ending),
]


def run_step(b, name, goal, kw):
    if callable(goal) and getattr(goal, '__name__', '').startswith('act') or kw.get('act'):
        return goal(b)
    if getattr(goal, '__name__', '') == 'f':
        return goal(b)
    s = b.seek(goal, **kw)
    return b.dismiss_pages()


def main():
    fresh = 'fresh' in sys.argv
    b = bot.Bot()
    done = 0
    marks = []
    if not fresh and os.path.exists(PROG):
        p = json.load(open(PROG))
        names = [r[0] for r in ROUTE]
        keep = len(p['names'])
        for a in sys.argv[1:]:
            if a.startswith('from='): keep = min(keep, int(a[5:]))
        while keep and p['names'][:keep] != names[:keep]: keep -= 1
        if keep:
            log = p['log'][:p['marks'][keep - 1]]
            print('replaying %d steps' % keep)
            for chunk in range(1, len(log), 40):     # (log[0] is the boot, done already)
                b.cmd('; '.join(log[chunk:chunk + 40]), log=False)
            b.log = list(log)
            done = keep
            marks = p['marks'][:keep]
            print('  at', b.state())
    for i in range(done, len(ROUTE)):
        name, goal, kw = ROUTE[i]
        print('== %d %s' % (i, name))
        s = run_step(b, name, goal, kw)
        print('   ', b.state(), 'cells left out', b.cmd('peek nfull 1')[-1][-2:])
        shot(b, '%02d' % i)
        marks.append(len(b.log))
        json.dump({'names': [r[0] for r in ROUTE[:i + 1]], 'log': b.log, 'marks': marks}, open(PROG, 'w'))
    b.save_log(os.path.join(OUT, 'playthrough.ube'))
    print('route done:', b.state())


if __name__ == '__main__':
    main()
