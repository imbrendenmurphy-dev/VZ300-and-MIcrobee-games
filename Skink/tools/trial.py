"""trial.py - the time trials: proves that every cavern can be cleared on its
own, and gives the par times.

A trial is one cavern as at the start of the game, with the player at its
entrance and the switches of the *other* caverns thrown (its gates that are
worked from elsewhere are open).  Ways out to other caverns are blocked.  It
ends when the cavern's gems, pieces and beasts are all gone.  The pilot
(solve.py) plays each with the moves of the full solution.

    py tools/trial.py          show the times
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine  # noqa: E402
import solve  # noqa: E402
import solution  # noqa: E402
import world  # noqa: E402
from engine import W, M, E  # noqa: E402

NEED = {E[n] for n in ('GEM', 'CAGE', 'SAFE', 'PIECE', 'EGG', 'EGGF', 'HATCH1', 'HATCH2', 'HATCH3', 'MONSTER')}


class Cleared(Exception):
    pass


class TrialGame(engine.Game):
    def __init__(self, wd, r, pos):
        engine.Game.__init__(self, wd)
        for i in range(self.N):
            self.unpack(i)
        self.flags = flags_of(wd, r)
        self.fixup(r)
        self.enter_region(r, pos)
        self.tick = 0

    def do_transport(self, t):
        if self.wd.trans_at(self.region, t).dregion != self.region:
            self.events.append('blocked')
            return
        engine.Game.do_transport(self, t)

    def cleared(self):
        b = self.base()
        return not any(v & M in NEED for v in self.mem[b:b + engine.RSZ])


class TrialPilot(solve.Pilot):
    def step(self, d, check=True):
        ev = solve.Pilot.step(self, d, check)
        if self.g.cleared():
            raise Cleared
        return ev


def flags_of(wd, r):
    return sum(1 << i for i, sw in enumerate(wd.switches) if sw.region != r)


def starts(wd):
    """where each trial starts: where the first way into the cavern arrives"""
    pos = {wd.start_region: wd.start_pos}
    for t in wd.trans:
        if t.region != t.dregion:
            p = pos.get(t.dregion)
            if t.dregion != wd.start_region and (p is None or t.dpos < p):
                pos[t.dregion] = t.dpos
    return [pos[i] for i in range(len(wd.regions))]


def play(wd, r, pos):
    """the directions, one a tick, that clear cavern r"""
    g = TrialGame(wd, r, pos)
    log = []
    pl = TrialPilot(g, log)
    key = wd.regions[r].key
    cmds = [c for k, cs in solution.SOLUTION if k == key for c in cs]
    if key == 'J':
        cmds = cmds[1:]                         # to the mould before it spreads
    try:
        for c in cmds + [('collect',), ('collect',)]:
            op = c[0]
            if op == 'go':
                pl.go(*c[1:])
            elif op == 'into':
                p = (c[2] + 1) * W + c[1] + 1
                v = g.cell(p) & M
                if v == E['GATE'] or (v == E['TRANS'] and wd.trans_at(r, p).dregion != r):
                    continue                    # a way out
                pl.go(c[1], c[2], into=True)
            elif op == 'mv':
                pl.moves(c[1])
            elif op == 'seq':
                pl.seq(*c[1:])
            elif op == 'wait':
                for _ in range(c[1]):
                    pl.step(0)
            elif op == 'collect':
                pl.collect(*c[1:])
            elif op == 'until':
                for _ in range(c[4]):
                    if g.cell((c[2] + 1) * W + c[1] + 1) & M == E[c[3]]:
                        break
                    pl.step(0)
                else:
                    raise solve.Fail('until never happened')
    except Cleared:
        return log
    raise solve.Fail('trial %s not cleared\n%s' % (key, g.show()))


def run_all(wd):
    return [(r, pos, play(wd, r, pos)) for r, pos in enumerate(starts(wd))]


if __name__ == '__main__':
    wd_ = world.load()
    for r_, pos_, log_ in run_all(wd_):
        print('%s %-15s start (%2d,%2d)  %4d ticks  %5.1f s' % (
            wd_.regions[r_].key, wd_.regions[r_].name, pos_ % W, pos_ // W, len(log_), len(log_) * .12))
