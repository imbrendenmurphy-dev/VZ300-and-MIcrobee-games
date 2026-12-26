"""A bot plays one section of the real program in vzemu, by the way BOT in levels.py.   py tools/bot.py SECTION [SPEED DELAY SLIP SEED] [record] [trace] [falls=N]
'record' keeps its stick as the demonstration of that section (src/demoN.bin; build again).   py tools/bot.py all [...] plays all eighteen, six at a time"""
import sys, os, subprocess, numpy as np
if sys.argv[1] == 'all':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        for o in ex.map(lambda k: subprocess.run([sys.executable,'tools/bot.py',str(k)]+sys.argv[2:],capture_output=True,text=True), range(18)): print((o.stdout.strip().split('\n') or [''])[-1] if not o.returncode else o.stderr[-300:], flush=True)
    sys.exit()
os.environ['SECTION'] = sys.argv[1]; sys.path.insert(0,'tools')
import course
SEC = int(sys.argv[1]); BITS = {(1,0):10,(0,1):6,(-1,0):5,(0,-1):9,(1,1):2,(-1,-1):1,(1,-1):8,(-1,1):4,(0,0):0}
class VZ:
    def __init__(s, setup=''):
        s.p = subprocess.Popen(['../VZonPC/vzemu.exe','-i'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
        s.do('sdsave off; sdspc 64; sdstrict on; sd release; sym build/main.sym; sdlat 6000 500; sdspi 13; joyif split; '+setup+'vz release/PLUMMET.VZ; until film_table 1500; frames 30')
    def do(s, c):
        s.p.stdin.write(c+'\n'); s.p.stdin.flush(); o = []
        while True:
            l = s.p.stdout.readline()
            if not l or l.strip() == '.': return o
            o.append(l.strip())
def nums(o):
    d = {}
    for l in o:
        if ' = ' in l: k,v = l.split(' = '); d[k.split()[0]] = int(v.split()[0])
        elif ': ' in l and not l.startswith('until'): k,v = l.split(': ',1); d[k.split()[0]] = int(v.split()[0],16)
    return d
if __name__ == '__main__':
    W = ('record','trace'); rec,tr = [w in sys.argv for w in W]; a = [float(x) for x in sys.argv[2:] if x not in W and '=' not in x]; a += [9,0,0,0][len(a):]; sp,delay,slip,seed = a[0],int(a[1]),a[2],int(a[3]); rng = np.random.default_rng(seed); most = int([x[6:] for x in sys.argv if x.startswith('falls=')][0]) if any(x.startswith('falls=') for x in sys.argv) else 6
    WAYP = course.BOT; v = VZ(); v.do(f'poke scbuf+8 5; poke pick {SEC//3}; poke skip {SEC%3}; down J1FIRE; until choose.l 600; frames 4; up J1FIRE; frames 12; down J1FIRE; until play 300; up J1FIRE; until play.good 300'); w = 0; q = [0]*delay; log = []; falls = 0; path = []; old = 0; ov = 0; where = []; res = 'never got there'; stuck = 0; best = 0
    s16 = lambda x: x-65536 if x > 32767 else x
    for t in range(1900):
        d = nums(v.do('until update 600; peekw px; peekw py; peekw pz; peekw vx; peekw vy; peek over 1; peek safen 1; peekw camn; peek cursec 1; peek phase 1; peek air 1'))
        x,y,z,vx,vy = [(d[k] if k in ('px','py') else s16(d[k]))/n for k,n in (('px',512),('py',512),('pz',512),('vx',655),('vy',655))]
        path.append((x,y,z,vx,vy,d['air'],d['over'],d['phase']))
        if tr: print(f"{t:4d} cell {x/3:5.2f},{y/3:5.2f} z {z:5.1f} v {vx:5.1f},{vy:5.1f} air {d['air']:3d} over {d['over']} way {w} ph {d['phase']}")
        if d['over'] != ov and d['over']: where.append(f"{['','over the edge','smashed','home','out of time','in'][d['over']]} at {x/3:.1f},{y/3:.1f} way {w} ({t/25:.0f} s)")
        if ov and not d['over']:
            falls += 1; w = min(range(len(WAYP)),key=lambda k:np.hypot(WAYP[k][0]*3-x,WAYP[k][1]*3-y)); n = min(w+1,len(WAYP)-1); w = n if np.hypot(WAYP[n][0]*3-x,WAYP[n][1]*3-y) < 3*np.hypot(WAYP[n][0]-WAYP[w][0],WAYP[n][1]-WAYP[w][1]) else w
            if falls >= most: break
        ov = d['over']
        if ov == 5: res = 'done'; break
        if ov == 4: break
        while w < len(WAYP)-1 and np.hypot(WAYP[w][0]*3-x,WAYP[w][1]*3-y) < 2: w += 1; stuck = t
        if w < len(WAYP)-1 and np.hypot(WAYP[w+1][0]*3-x,WAYP[w+1][1]*3-y) < .8*np.hypot(WAYP[w][0]*3-x,WAYP[w][1]*3-y): w += 1; stuck = t
        dd = np.array([WAYP[w][0]*3-x,WAYP[w][1]*3-y]); go = WAYP[w][2] if len(WAYP[w]) > 2 else sp; e = dd/max(np.hypot(*dd),1.5)*go-np.array([vx,vy])+rng.normal(0,slip,2); q.append(BITS[tuple(int(np.sign(k))*(abs(k)>1) for k in e)]); b = q.pop(0)
        if b != old: v.do(f'joy 0 {255-(b&15):02X}')
        old = b; log.append(b); v.do('until present 20')
        if t-stuck > 500: res = f'stuck at {x/3:.1f},{y/3:.1f} way {w}'; break
    print(f"section {SEC:2d} speed {sp:.0f}: {res} after {t/25:.1f} s, falls {falls};", '; '.join(where)); v.p.stdin.write('quit\n'); v.p.stdin.flush()
    for q_ in sys.argv:
        if q_.startswith('save='): np.save(q_[5:],np.array(path))      # where the marble was in each picture (tools/guide.py)
    if rec and res == 'done':
        o = bytearray(); k = 0; log += [0]*3
        while k < len(log):
            n = 1
            while k+n < len(log) and log[k+n] == log[k] and n < 255: n += 1
            o += bytes((n,log[k])); k += n
        open('src/demo%d.bin' % SEC,'wb').write(bytes(o)+bytes((60,0,0)))
