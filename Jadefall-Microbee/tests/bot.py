"""bot.py - drive JADEFALL in ubemu interactively (ubemu -i, with snap/restore).

A small planner for scripted playthroughs: from the current state it tries short
input segments (run, jump, climb, wait; several lengths), keeps the best few by
distance to a waypoint (a beam search), rewinds with snap/restore, and never
keeps a branch where Kit died.  Every kept input is logged, so a finished run
replays as a plain ubemu script (no search) - see playthrough.py.
"""
import os, sys, subprocess, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMU = os.path.join(os.path.dirname(ROOT), 'Microbee', 'uBonPC', 'ubemu.exe')

KEYS = {'L': 'O', 'R': 'P', 'U': 'Q', 'D': 'A', 'J': 'SPACE'}
PEEKS = ['cur_room', 'p_x+1', 'p_y+1', 'p_state', 'deaths', 'frame_ct', 'stones', 'treasures',
         'p_on', 'p_rope', 'ending'] + ['flags+%d' % i for i in range(32)]


class St:
    def __init__(self, v):
        (self.room, self.x, self.y, self.state, self.deaths, self.fc, self.stones, self.treasures,
         self.on, self.rope, self.ending) = v[:11]
        self.flags = v[11:]

    def has(self, flag):
        return bool(self.flags[flag >> 3] & (1 << (flag & 7)))

    def key(self):
        return (self.room, self.x // 2, self.y // 2, self.state, tuple(self.flags))

    def __repr__(self):
        return 'room %d (%d,%d) %s deaths %d stones %d' % (self.room, self.x, self.y,
                                                         'GACRSD'[self.state] if self.state < 6 else self.state,
                                                         self.deaths, self.stones)


def keyline(combo, frames):
    ks = [KEYS[c] for c in combo]
    s = ['down %s' % k for k in ks] + ['frames %d' % frames] + ['up %s' % k for k in ks]
    return '; '.join(s)


class Bot:
    def __init__(self):
        self.p = subprocess.Popen([EMU, '-i'], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(os.path.join(ROOT, 'tests', 'out', 'ubemu.err'), 'w'), text=True, bufsize=1)
        self.log = []               # the inputs kept, as ubemu commands
        self.lookahead = 25
        self.n = 0
        sys.path.insert(0, os.path.join(ROOT, 'tools')); import ube
        self.cmd('quiet; crash; ' + ube.boot().strip().replace(chr(10), '; '), log=True)

    def cmd(self, s, log=False):
        self.p.stdin.write(s + '\n'); self.p.stdin.flush()
        out = []
        while True:
            ln = self.p.stdout.readline()
            if ln == '':
                raise RuntimeError('ubemu stopped (crash?) after: ' + s + '\n' + '\n'.join(out[-5:]))
            ln = ln.rstrip('\n')
            if ln == '.': break
            out.append(ln)
        if log: self.log.append(s)
        return out

    def peeks(self):
        return '; '.join('peekb 2 %s 1' % p for p in PEEKS)

    @staticmethod
    def parse(out):
        v = [int(m.group(1), 16) for m in (re.match(r'^(?:block \d+|\S+) [0-9A-F]{4}: ([0-9A-F]{2})', l) for l in out) if m]
        return St(v[-len(PEEKS):])

    def state(self):
        return self.parse(self.cmd(self.peeks()))

    def do(self, s):
        """run commands for real (logged)"""
        self.cmd(s, log=True)
        return self.state()

    def hold(self, combo, frames):
        return self.do(keyline(combo, frames))

    def pc(self):
        out = self.cmd('regs')
        m = re.search(r'PC=\w+ (\S+)', ' '.join(out))
        return m.group(1) if m else ''

    def dismiss_pages(self):
        """a journal page or sign waits for fire: press it (until play goes on)"""
        for _ in range(6):
            s0 = self.state()
            self.do('frames 4')
            s1 = self.state()
            if s1.fc != s0.fc: return s1
            self.do('tap SPACE 3; frames 30')
        return self.state()

    def snap(self):
        self.n += 1
        name = 's%d' % self.n
        self.cmd('snap ' + name)
        return name

    # ---------------------------------------------------------------- search
    def seek(self, goal, combos=('', 'L', 'R', 'J', 'LJ', 'RJ', 'U', 'D'), durs=(3, 8, 16, 30),
             beam=7, depth=16, settle=0, verbose=True, _tries=12, timed=False):
        """goal(st) -> (distance, done).  Beam search over input segments; plays the best
        path for real (logged) and returns the final state, or raises."""
        root = self.snap()
        s0 = self.state()
        d0, ok = goal(s0)
        if ok: return s0
        nodes = [(d0, root, [], s0)]
        seen = {s0.key()}
        best = (d0, root, [], s0)
        for lvl in range(depth):
            cand = []
            for (d, name, path, st) in nodes:
                for combo in combos:
                    for f in durs:
                        seg = keyline(combo, f) + ('; frames %d' % settle if settle else '')
                        s = self.parse(self.cmd('restore %s; %s; %s' % (name, seg, self.peeks())))
                        if s.fc == st.fc:           # a region's title card?
                            s = self.parse(self.cmd('frames 120; ' + self.peeks())); seg += '; frames 120'
                        if s.fc == st.fc:           # paused on a page
                            s = self.parse(self.cmd('tap SPACE 3; frames 30; ' + self.peeks()))
                            seg += '; tap SPACE 3; frames 30'
                        if s.deaths != s0.deaths or s.state == 5: continue
                        k = s.key() + ((s.fc // 12,) if timed else ())
                        if k in seen: continue
                        seen.add(k)
                        dd, ok = goal(s)
                        cand.append((dd, ok, name, path + [seg], s))
            if not cand:
                if lvl == 0 and _tries:     # nothing moves (a region loading): wait, try again
                    self.cmd('restore ' + root); self.do('frames 50')
                    return self.seek(goal, combos, durs, beam, depth, settle, verbose, _tries - 1, timed)
                break
            cand.sort(key=lambda c: (not c[1], c[0]))
            wins = [c for c in cand if c[1]]
            for dd, ok, name, path, s in wins:     # a win must not be doomed: idle 0.5 s and live
                t = self.parse(self.cmd('restore %s; %s; frames %d; %s' % (name, path[-1], self.lookahead, self.peeks())))
                if t.deaths == s0.deaths and t.state != 5:
                    return self._play(root, path, verbose)
            nodes = []
            for (dd, ok, name, path, s) in cand[:beam]:
                self.cmd('restore %s; %s' % (name, path[-1]))
                nodes.append((dd, self.snap(), path, s))
                if dd < best[0]: best = (dd, None, path, s)
            if verbose: print('   depth %d best %.1f %s' % (lvl, nodes[0][0], nodes[0][3]))
        if _tries > 9:              # the ropes and creatures will be somewhere else in a moment
            print('   (again, a little later)')
            self.cmd('restore ' + root); self.cmd('snapclear'); self.do('frames 23')
            return self.seek(goal, combos, durs, beam + 2, depth, settle, verbose, _tries - 1, timed)
        raise RuntimeError('seek failed; best %.1f at %s' % (best[0], best[3]))

    def first_that(self, cands, pred, lookahead=25):
        """try each candidate (a ubemu command line) from here; play the first that ends in a
        state pred() likes and still alive lookahead frames later.  For timing puzzles: a cart."""
        root = self.snap()
        s0 = self.state()
        for cmd in cands:
            s = self.parse(self.cmd('restore %s; %s; %s' % (root, cmd, self.peeks())))
            if s.deaths != s0.deaths or s.state == 5 or not pred(s): continue
            t = self.parse(self.cmd('frames %d; %s' % (lookahead, self.peeks())))
            if t.deaths != s0.deaths or t.state == 5: continue
            self.cmd('restore ' + root); self.cmd('snapclear')
            self.cmd(cmd, log=True)
            s = self.state()
            print('  ->', s, ' (%s)' % cmd)
            return s
        raise RuntimeError('no candidate worked from %s' % s0)

    def _play(self, root, path, verbose):
        self.cmd('restore ' + root); self.cmd('snapclear')
        for seg in path: self.cmd(seg, log=True)
        s = self.state()
        if verbose: print('  ->', s, ' (%d segments)' % len(path))
        return s

    def save_log(self, fn):
        open(fn, 'w', newline=chr(10)).write('\n'.join(['# JADEFALL playthrough - replay with: ubemu.exe ' + os.path.basename(fn)] +
                                      [c for l in self.log for c in l.split('; ')]) + '\n')


def to(room, x, y, tol=3, states=(0,), ytol=2, via=None):
    """goal: stand (or climb...) at x,y in a room.  via = (x, y) in the room Kit is in
    now: the way out towards it (an exit), while he isn't there yet."""
    start = []
    def g(s):
        if not start: start.append(s.room)
        if s.room == room:
            d = abs(s.x - x) + 1.5 * abs(s.y - y)
        elif via:
            d = 300 + abs(s.x - via[0]) + 1.5 * abs(s.y - via[1]) + (0 if s.room == start[0] else 300)
        else:
            d = 400 + abs(s.x - x) + 1.5 * abs(s.y - y)
        return d, (s.room == room and abs(s.x - x) <= tol and abs(s.y - y) <= ytol and s.state in states)
    return g


def in_room(room, states=(0, 2, 3, 4), x=None):
    def g(s):
        d = 0 if s.room == room else 400
        if x is not None: d += abs(s.x - x)
        return d, s.room == room and s.state in states
    return g


def then(flag, first, second):
    """goal: first (until flag is set: an item picked up, a lever pulled), then second"""
    def g(s):
        if not s.has(flag):
            d, ok = first(s)
            return 1000 + d, False
        return second(s)
    return g

def grab(first, second, n=1):
    """goal: first until the treasure count has gone up by n (a coin, gem, idol or mask
    picked up), then second"""
    base = []
    def g(s):
        if not base: base.append(s.treasures)
        if s.treasures < base[0] + n:
            d, ok = first(s)
            return 1000 + d, False
        return second(s)
    return g