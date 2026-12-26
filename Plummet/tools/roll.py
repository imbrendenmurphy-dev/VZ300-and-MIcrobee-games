"""Rolling, falling and landing, in a form a Z80 can do (floor heights by table, four feelers for walls, 4 sub-steps, 25 pictures a second), and a bot."""
import sys; sys.path.insert(0,'tools')
from table import *
PUSH, GRAV, DRAG, BREAK = 26., 62., .984, 27.
WAYP = [(3,2),(6,2),(8.2,1.5),(8.4,3.8),(10.5,4.2),(10.5,8.6),(10.5,12),(10.5,14.6),(12.4,15.5),(17.6,15.5),(18.5,17.2),(18.5,22.5),(18,26)]
class Marble:
    def __init__(s): s.p = np.array([2*C,2*C,0.]); s.p[2] = ground(*s.p[:2],0); s.v = np.zeros(3); s.t = 0; s.cam = 0.; s.state = ''; s.hits = 0; s.air = 0; s.maxjump = 0; s.top = 0
    def phase(s): return s.t//2 % PHASES
    def step(s, stick):                                     # stick: -1/0/1 along each side of the course
        n = max(np.hypot(*stick),1); ph = s.phase()
        for _ in range(4):
            x,y,z = s.p; g = float(ground(x,y,ph)); floor = z <= g+.12
            if floor:
                i,j = int(x//C), int(y//C); a = np.array([stick[0]/n*PUSH-sx[i,j]/C*GRAV*.6, stick[1]/n*PUSH-sy[i,j]/C*GRAV*.6])
                if s.v[2] < -BREAK: s.state = 'broke'; return
                s.v[:2] = (s.v[:2]+a/100)*DRAG**.5; s.v[2] = 0; s.p[2] = max(g, z-.12) if g<z else min(g, z+.35)
            else: s.v[2] -= GRAV/100; s.p[2] = max(z+s.v[2]/100, g); s.air += 1
            s.p[:2] += s.v[:2]/100
            for k,sg in ((0,1),(0,-1),(1,1),(1,-1)):        # feelers
                q = s.p[:2].copy(); q[k] += sg*.95
                if ground(*q,ph) > s.p[2]+.8:
                    edge = np.floor(q[k]/C)*C if sg>0 else np.ceil(q[k]/C)*C; s.p[k] = edge-sg*.95
                    if s.v[k]*sg > 0: s.v[k] *= -.35; s.hits += 1
        if s.p[2] < -6: s.state = 'lost'
        elif np.hypot(s.p[0]-18*C, s.p[1]-26*C) < 2: s.state = 'home'
        s.top = max(s.top, np.hypot(*s.v[:2])); want = nominal(s.p[0]+s.v[0]*.15, s.p[1]+s.v[1]*.15); d = want-s.cam
        lim = 5; mv = np.clip(np.round(d*.3) if abs(d)>2 else 0,-lim,lim); s.maxjump = max(s.maxjump,abs(mv)); s.cam += mv; s.t += 1
def bot(m, w, speed, rng, slip):
    if np.hypot(*(np.array(WAYP[w])*C-m.p[:2])) < 2.0 and w < len(WAYP)-1: w += 1
    d = np.array(WAYP[w])*C-m.p[:2]; e = d/max(np.hypot(*d),1.5)*speed-m.v[:2]+rng.normal(0,slip,2); return [int(np.sign(q))*(abs(q)>1.) for q in e], w
def play(speed=12., delay=0, slip=0., seed=0, limit=1500):
    m = Marble(); rng = np.random.default_rng(seed); w = 0; q = [[0,0]]*delay; log = []
    while not m.state and m.t < limit:
        st, w = bot(m,w,speed,rng,slip); q.append(st); m.step(q.pop(0)); log.append((*m.p,int(m.cam),m.phase()))
    return m, log
if __name__ == '__main__':
    sp = float(sys.argv[1])
    for delay,slip in ((0,0.),(5,2.)):
        r = [play(sp,delay,slip,k)[0] for k in range(6 if slip else 1)]; print('speed',sp,'delay',delay*40,'ms:',[(m.state or f'stuck at {m.p.round(1)}',round(m.t/25,1)) for m in r],'top',round(max(m.top for m in r),1),'camera jump <=',max(m.maxjump for m in r))
