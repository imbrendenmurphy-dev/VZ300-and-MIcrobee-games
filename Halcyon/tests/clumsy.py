"""0.9.19: the whole game in one go (tests/journey.py), by somebody who knows the way but has slow hands: keys forgotten, foes seen late or not at all, and guardians fought as in tests/skill.py by one whom nobody has told how.  Nothing is poked or healed.   py tests/clumsy.py [middling | beginner] [seed]
-> build/t/clumsy_WHO.txt: where the hearts go, and where one is beaten"""
import sys, os, random, pickle, collections; os.environ.setdefault('MOST', '40000'); sys.path[:0] = ['tools', 'tests']
import journey as J, skill as K, voyage as V, whole as W; S = V.S
who = (sys.argv[1:] + ['beginner'])[0]; seed = int((sys.argv[2:] + ['1'])[0]); PK = pickle.load(open('build/packs.sym', 'rb')); Q = K.P[who]; NOTICE = dict(skilled=.95, middling=.7, beginner=.4)[who]
class Run(J.Run):
    rnd = random.Random(seed); clumsy = False
    def __init__(s, *a): s.where_lost = collections.Counter(); s.where_dead = collections.Counter(); s.told = []; super().__init__(*a)
    def run(s, n):
        a, d = getattr(s, 'hits', 0), s.dead; super().run(n)
        if s.live and (getattr(s, 'hits', 0) > a or s.dead > d): k = s.key_(); s.where_lost[k] += getattr(s, 'hits', 0) - a; s.where_dead[k] += s.dead - d
    def way(s, goal, name=None):
        """as anybody does: beaten, or not quite through the door?  Then once more from where one stands"""
        did = []
        for i in range(12):
            k, d = s.key_(), s.dead
            try: did += super().way(goal, name) or []
            except (V.Lost, AssertionError) as e:
                s.mark('once more, in %s: %s' % (s.key_(), str(e)[:60])); s.hold(()); s.run(60); s.settle()
                if s.key_() != k: return did
                if i == 11: raise
                s.go_random(); continue
            s.settle()
            if s.key_() != k or s.dead == d and not (isinstance(goal, str) and goal[0] == 'D'): return did
            if s.dead == d: s.mark('at the door still, at %s' % s.g('hx', 2)); s.go_random()
        raise V.Lost('not there after twelve tries: %s' % goal)
    def go_random(s): super().hold([s.rnd.choice(['UP', 'DOWN', 'LEFT', 'RIGHT'])]); s.run(8 + s.rnd.randrange(16)); super().hold(()); s.settle()
    def go(s, goal, near=0, fight=True):
        s.clumsy = True
        try: return super().go(goal, near, fight and (s.burn or s.rnd.random() < NOTICE))
        finally: s.clumsy = False
    def hold(s, ks):
        if s.clumsy and s.live and set(ks) and s.rnd.random() < Q['lapse'] * .35:                       # a finger too late: what was held stays held for a moment, or nothing is
            super().hold(s.down if s.rnd.random() < .5 else ()); s.run(6)
        super().hold(ks)
    def sym(s, n): return PK[s.key_()][n]
    zspot = K.LN.Z['S0']
    def fight(s, k):
        s.mark('the guardian'); o = K.fight(s, k, who, seed, False); s.told.append((k, o)); s.mark('%s: %d s, out of hearts %d times, hearts lost %d' % (K.NAMES[k], o['t'], o['beaten'], o['lost'])); s.settle()
J.KEEP = 'clumsy_' + who
if __name__ == '__main__':
    r = Run('good'); bad = 0; out = open('build/t/clumsy_%s.txt' % who, 'w')
    try: J.play(r); print('ALL OF IT, IN ONE GO')
    except (V.Lost, AssertionError, OSError, StopIteration) as e:
        bad = 1; print('*** %s %s' % (type(e).__name__, e)); print(r.key_(), r.g('hx', 2), 'tide, night', r.peek(S + 9, 2), *r.do('screen build/t/lost_clumsy_%s.png 2' % who))
    print(who, '%.0f minutes, beaten %d times, hearts lost %d' % (r.t / 3000, r.dead, getattr(r, 'hits', 0))); print('hearts lost in', dict(r.where_lost.most_common())); print('beaten in', {k: v for k, v in r.where_dead.most_common() if v})
    for k, o in r.told: print('  ', K.NAMES[k], o)
    out.write('\n'.join(map(str, r.ev))); r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True); sys.exit(bad)
