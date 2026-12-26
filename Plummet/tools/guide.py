"""Films the guide to the floors: real runs (build/pathN.npy: py tools/bot.py N 9 0 0 0 save=build/pathN.npy), seen from nearer, with a word on each.
py tools/guide.py K  films share K (0-7), then join -> build/guide.npy and build/guide.json; sheet OUT.png to look; wav OUT.wav to listen"""
import os, sys, json; sys.path[:0] = ['tools','.']
import numpy as np, chimes, ride
BAR = 48; ROWS = 44; G, Y, B, R = 0, 1, 2, 3
#         section, its first picture, name, what it does, how far the camera drifts round
SHOTS = [(0,  18,'SLOPES','BRIGHT FLOORS RUN DOWNHILL',14),
         (3, 236,'BELTS','THE ARROWS CARRY YOU ALONG',-14),
         (16, 32,'GOO','STICKY, BUT CATCHES A BIG FALL',16),
         (7,  36,'WATER','SLOWS YOU. A SOFT LANDING',-16),
         (6,  20,'HOLLOWS','SWING DOWN AND UP THE FAR SIDE',18),
         (9,  12,'ICE','NO GRIP: STEER EARLY',-12),
         (9, 184,'GLASS','IT COMES AND GOES. BE QUICK!',14),
         (12,226,'BOUNCERS','UP YOU GO! STEER IN THE AIR',-14),
         (2, 172,'RED FLOORS','THEY RISE AND SINK. PICK A GAP',14),
         (4,  40,'FLAILS','THEY BAT YOU AWAY. TIME IT',-16),
         (4, 214,'LIFTS','ROLL ON WHILE IT IS LOW',12),
         (0, 246,'PIPES','THE WAY ON: ROLL RIGHT IN',-10)]
START = [BAR+2*BAR*k for k in range(len(SHOTS)+1)]; N = START[-1]+BAR; LONG = 2*BAR
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
F = dict(zip(GL,"""75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def text(a,s,y,c,k=1,x=None):                                             # k = 1 or 2: how big
    x = (128-len(s)*4*k+k)//2 if x is None else x
    for n,ch in enumerate(s):
        for r,d in enumerate(F[ch]):
            for b in range(3):
                if int(d)>>(2-b)&1: a[y+r*k:y+r*k+k,x+(n*4+b)*k:x+(n*4+b)*k+k] = c
# ---------------------------------------------------------------- the big letters: fat and round, with red sides like the title's; every O is a marble
FAT = dict(A="..###../.#####./##...##/##...##/#######/#######/##...##/##...##", B="######./#######/##...##/######./######./##...##/#######/######.", C="..####./.######/###..../##...../##...../###..../.######/..####.",
 D="#####../######./##..###/##...##/##...##/##..###/######./#####..", E=".######/#######/##...../######./######./##...../#######/.######", F=".######/#######/##...../######./######./##...../##...../##.....",
 G="..####./.######/###..../##..###/##..###/###..##/.######/..####.", H="##...##/##...##/##...##/#######/#######/##...##/##...##/##...##", I="####/####/.##./.##./.##./.##./####/####",
 K="##...##/##..###/##.###./#####../#####../##.###./##..###/##...##", L="##...../##...../##...../##...../##...../##...../#######/.######", N="##...##/###..##/####.##/#######/##.####/##..###/##...##/##...##",
 P="######./#######/##...##/##...##/#######/######./##...../##.....", R="######./#######/##...##/##..###/######./#####../##.###./##..###", S=".######/#######/##...../######./.######/.....##/#######/######.",
 T="########/########/...##.../...##.../...##.../...##.../...##.../...##...", U="##...##/##...##/##...##/##...##/##...##/##...##/#######/.#####.", W="##....##/##....##/##.##.##/##.##.##/########/########/###..###/.#....#.",
 Y="##...##/##...##/###.###/.#####./..###../..###../..###../..###..")
FAT = {k: np.array([[c == '#' for c in r] for r in v.split('/')]) for k,v in FAT.items()}
def wide(ch): return 4 if ch == ' ' else 9 if ch == 'O' else FAT[ch].shape[1]
def fat(a, s, y, move=lambda n,c: (0,0,True), ink=Y, side=R, spin=0., drip=None):      # y = the top row; move(letter, its middle) -> across, down, seen?
    x = (128-sum(wide(c)+2 for c in s)+2)//2; h,w = a.shape; todo = []
    for n,ch in enumerate(s):
        if ch != ' ': dx,dy,on = move(n,x+wide(ch)/2); todo += [(n,ch,x+int(round(dx)),y+int(round(dy)))] if on else []
        x += wide(ch)+2
    def put(m, x0, y0, c):
        yy,xx = np.nonzero(m); yy = yy+y0; xx = xx+x0; q = (yy>=0)&(yy<h)&(xx>=0)&(xx<w); a[yy[q],xx[q]] = c
    yy,xx = np.mgrid[0:8,0:9]; disc = np.hypot((xx-4)/4.6,(yy-3.5)/4.05) < 1
    for n,ch,x,y in todo:                                                 # the sides first: down and to the right
        m = disc if ch == 'O' else FAT[ch]; put(m,x+1,y+1,side)
        if ch != 'O': put(m,x,y+1,side)
        if drip is not None and ch != 'O':
            for c in range(1,m.shape[1],3):
                if m[7,c]: put(np.ones((1+int(1.5+1.5*np.sin(drip*.13+n*2.1+c)),1),bool),x+c,y+8,side)
    for n,ch,x,y in todo:
        if ch != 'O': put(FAT[ch],x,y,ink); continue
        t = spin+n*.8; u = (xx-4)/4.6; v = (yy-3.5)/4.05; put(disc,x,y,G if ink == Y else Y); put(disc&(np.hypot(u-.55*np.cos(t),v-.55*np.sin(t))<.42),x,y,side); put(disc&(np.hypot(u+.35,v+.4)<.36),x,y,ink)
def manner(name, k):                                                      # each name moves as its floor does: k = pictures since it came; it settles to be read
    q = k/25; late = lambda n: max(0.,q-n*.05); ease = lambda t: np.exp(-t*7)
    if name == 'SLOPES': return lambda n,x: (-60*ease(late(5-n)),-1.5+n*.6-8*ease(late(5-n)),True)
    if name == 'BELTS': return lambda n,x: ((q*70+n*0)-70 if q < 1 else 0,(k//3+n)%2*.6 if q < 1 else 0,True)
    if name == 'GOO': return lambda n,x: (0,-12*ease(late(n*2))+.7*np.sin(q*3+n*1.3),True)
    if name == 'WATER': return lambda n,x: (0,1.5*np.sin(q*5-n*1.1)+10*ease(late(n)),True)
    if name == 'HOLLOWS': return lambda n,x: (0,2.4*np.cos((n-3)*np.pi/6)-1.2+1.2*np.sin(q*4)*np.sin((n-3)*.5)-10*ease(late(n)),True)
    if name == 'ICE': return lambda n,x: (90*np.exp(-q*3.2)*np.cos(q*5),0,True)
    if name == 'GLASS': return lambda n,x: (0,0,(k+n*17)%85 > 7 and q > n*.12)
    if name == 'BOUNCERS': return lambda n,x: (0,1.5-3.6*abs(np.sin(q*5-n*.55)),True)
    if name == 'RED FLOORS': return lambda n,x: (0,(1.6 if n < 3 else -1.2)*np.sin(q*3.1)+12*ease(late(n*.5)),True)
    if name == 'FLAILS': return lambda n,x: (-50*ease(q),(-5.5*np.sin(np.pi*min(1,((k-n*3-14)%44)/10)) if k > n*3+14 else 0),True)
    if name == 'LIFTS': return lambda n,x: (0,2*np.sin(q*3.1+n%2*np.pi),True)
    if name == 'PIPES': return lambda n,x: (0,13*ease(late(n*2))-1.6*np.sin(np.pi*min(1,late(n*2)*2)),True)
    return lambda n,x: (0,0,True)
def smooth(q,w):
    k = np.hanning(2*w+3)[1:-1]; k /= k.sum(); return np.stack([np.convolve(np.pad(q[:,c],w,'edge'),k,'valid') for c in range(q.shape[1])],1)
class Shot:
    def __init__(s, n):
        s.n = n; s.sec,s.t0,s.name,s.says,s.turn = SHOTS[n]; s.m = m = ride.load(s.sec); m.H = ROWS; p = np.load(f'build/path{s.sec}.npy'); s.p = p[s.t0:s.t0+LONG]
        if len(s.p) < LONG: s.p = np.concatenate([s.p,np.repeat(s.p[-1:],LONG-len(s.p),0)])
        lo = max(0,s.t0-30); q = p[lo:s.t0+LONG+30,:3].copy(); q[:,2] = np.maximum(q[:,2],p[s.t0:s.t0+LONG,2].min()); s.look = smooth(q,16)[s.t0-lo:]; s.look = np.concatenate([s.look,np.repeat(s.look[-1:],max(0,LONG-len(s.look)),0)])[:LONG]
        a = np.unwrap(np.radians([m.RAIL[ride.near(m,x,y)][2] for x,y,_ in s.look])); s.az = np.degrees(smooth(a[:,None],20)[:,0]); s.az += -50 if s.name == 'LIFTS' else 0; s.css = m.CSS; s.r = ride.Ride.__new__(ride.Ride); s.events()
        roll = np.r_[0,np.cumsum(np.hypot(*np.diff(s.p[:,:2],axis=0).T))]; s.roll = roll
    def floor(s, k):
        x,y = s.p[k,:2]; i,j = int(x//3),int(y//3); return int(s.m.mat[i,j]) if s.m.ground(x,y,int(s.p[k,7])) > s.m.VOID else 0
    def events(s):                                                        # what happens: (picture, what, how hard)
        s.ev = []; p = s.p
        for k in range(1,LONG):
            dv = p[k,2]-2*p[k-1,2]+p[k-2,2] if k > 1 else 0; f = s.floor(k); hit = -(p[k-1,2]-p[k-2,2])*25 if k > 1 else 0
            if p[k-1,5] > 0 and hit > 4 and dv > .1: s.ev.append((k,('chink','splash','squelch')[f] if f < 3 else 'boing' if f == 8 else 'chink',min(1,hit/25)))
            elif f == 8 and p[k,2]-p[k-1,2] > .25 and p[k-1,2]-p[k-2,2] < .05: s.ev.append((k,'boing',1))
            if len(s.ev) > 1 and s.ev[-1][0]-s.ev[-2][0] < 4 and s.ev[-1][1] == s.ev[-2][1]: s.ev.pop()
            if f in (1,2) and p[k,5] == 0 and k%7 == 0: s.ev.append((k,'bubble',f))
            if f not in (1,2) and p[k,5] == 0 and any(s.floor(max(0,k-b)) in (1,2) for b in (10,20,30)) and k%8 == 0: s.ev.append((k,'drip',0))
    def picture(s, k):
        ss = 2; m = s.m; ph = int(s.p[k,7]); tg = s.look[k]+np.array([0,0,1.]); az = s.az[k]+s.turn*(k/LONG-.5); el = 40.; D = 62.; lens = 5.4*2*D*(1+.10*k/LONG); e = s.r.eye(tg,el,az,D); f,r,u = s.r.basis(el,az)
        w,h = 128*ss,ROWS*ss; gx,gy = np.meshgrid((np.arange(w)+.5)/ss,(np.arange(h)+.5)/ss); CY = 24; d = f+((gx-64)*2/lens)[...,None]*r+((CY-gy)*3/lens)[...,None]*u; dith = m.BAYER[(np.arange(h)//ss%4)[:,None],np.arange(w)//ss%4]
        def trace(n,ph,ss_): return s.r.scene(m,e,d,ph,ss)
        keep = m.trace; m.trace = trace; low,_,T,_ = m.render(0,ph,ss,True); m.trace = keep; out = low.repeat(ss,0).repeat(ss,1); mb = s.p[k,:3]+np.array([0,0,1.])
        P = e+d*np.where(T<1e8,T,0)[...,None]; sh = (T<1e8)&(np.hypot(P[...,0]-mb[0]-.35*(mb[2]-P[...,2]),P[...,1]-mb[1]+.1*(mb[2]-P[...,2]))<1.05)&(P[...,2]<mb[2]-.2)&(P[...,2]>mb[2]-14); out = np.where(sh&(dith<.72),B,out)
        o = e-mb; bb = d@o; dd = (d*d).sum(-1); q2 = bb*bb-dd*(o@o-1.); tm = np.where(q2>0,(-bb-np.sqrt(np.maximum(q2,0)))/dd,1e9); nr = np.where(bb*bb-dd*(o@o-1.42)>0,-bb/dd,1e9)
        out = np.where((nr<1e8)&(nr-1.2/60<T),B,out); V = o+d*np.where(tm<1e8,tm,0)[...,None]; v = s.p[k,3:5]; a = s.roll[k]; vv = s.p[max(0,k-3):k+4,3:5].mean(0); q = vv/max(np.hypot(*vv),.1); fw = np.array([q[0],q[1],0]); x1 = V@fw*np.cos(a)-V[...,2]*np.sin(a); x2 = V@fw*np.sin(a)+V[...,2]*np.cos(a); ax = np.array([-q[1],q[0],0])
        lit = V@(np.array([-.55,.25,.8])); lc = G if s.css else Y; c = np.where((abs(x1)<.30)|(np.hypot(x2-.75,V@ax)<.45),R,lc); c = np.where((lit<-.15)&(dith<.6),R,c); c = np.where(lit<-.62,B,c); c = np.where(lit>.93,lc,c); out = np.where((tm<1e8)&(tm-.02<T),c,out)
        x = np.stack([(out==q).reshape(ROWS,ss,128,ss).sum((1,3)) for q in range(4)],-1).argmax(-1); a = np.full((64,128),B); a[:ROWS] = x; s.bits(a,k,e,f,r,u,lens,CY,T)
        ink = G if s.css else Y; b = a[ROWS:58].copy(); fat(b,s.name,3,manner(s.name,k),ink,R,s.roll[k],k if s.name == 'GOO' else None); a[ROWS:58] = b; text(a,s.says,59,G); return a
    def bits(s, a, k, e, f, r, u, lens, CY, T):                           # splashes, bubbles, drops
        ink = G if s.css else Y
        def dot(p,shape):
            v = p-e; z = v@f; x = 64+v@r*lens/z/2; y = CY-v@u*lens/z/3; x,y = int(round(x)),int(round(y))
            if not (2 <= x < 125 and 2 <= y < ROWS-2) or T[y*2,x*2] < z-1.5: return
            if shape == 'drop': a[y-1:y+1,x] = ink; a[y,x+1] = ink
            else:
                q = 1 if shape == 'small' else 2; yy,xx = np.mgrid[-2:3,-3:4]; dd = np.hypot(xx/(q+.4),yy/(q*.75+.3)); w = a[y-2:y+3,x-3:x+4]
                if w.shape == (5,7): w[dd<1.05] = B; w[(dd<1.05)&(dd>.55)] = ink
        for t,what,hard in s.ev:
            g = k-t; rng = np.random.default_rng(t*7+s.n)
            if what in ('splash','squelch') and 0 <= g < 16:
                for n in range(16):
                    b = rng.uniform(0,6.28); v = rng.uniform(2.5,7); up = rng.uniform(9,19); q = g/25; p = s.p[t,:3]+np.array([np.cos(b)*(1+v*q),np.sin(b)*(1+v*q),.4+up*q-32*q*q])
                    if p[2] > s.p[t,2]-.2: dot(p,'drop')
            if what == 'bubble' and 0 <= g < 14:
                b = rng.uniform(0,6.28); dot(s.p[t,:3]+np.array([np.cos(b)*1.6,np.sin(b)*1.6,.5+g*.3+.0*g]),'small' if g < 4 else 'big')
            if what == 'drip' and 0 <= g < 9:
                b = rng.uniform(0,6.28); q = g/25; dot(s.p[t,:3]+np.array([np.cos(b)*(1+6*q),np.sin(b)*(1+6*q),1.4+5*q-32*q*q]),'drop')
def ball(a,x,y,r,spin,c=Y):
    yy,xx = np.mgrid[0:64,0:128]; u = (xx+.5-x)/r; v = (yy+.5-y)*1.5/r; d = np.hypot(u,v); a[d<1+1.3/r] = B; a[d<1] = c; a[(d<1)&(np.hypot(u-.55*np.cos(spin),v-.55*np.sin(spin))<.42)] = R; a[(d<1)&(np.hypot(u+.35,v+.4)<.3)] = G if c == Y else Y
def card(p, first):                                                       # the first and last two seconds: words, bubbles, drips, a marble passing through
    a = np.full((64,128),B); yy,xx = np.mgrid[0:64,0:128]
    for n in range(9):
        t = (p*1.3+n*23)%78; x = 8+(n*29)%116; d = np.hypot(xx+.5-x-1.5*np.sin(t*.35+n),(yy+.5-(66-t))*1.5); r = 2.5+n%3; a[(abs(d-r)<.8)] = G
    for n in range(5):
        t = (p+n*11)%30; x = 14+n*25; y = int(-2+t*t*.12)
        if 0 <= y < 62: a[max(0,y-2):y+1,x] = Y; a[y:y+2,x-1:x+2] = Y
    if first: lines = (('KNOW YOUR',15),('FLOORS',29))
    else: lines = (('NOW YOU TRY',20),)
    for s,y in lines:
        w = sum(wide(c)+2 for c in s); a[y-2:y+12,64-w//2-2:64+w//2+2] = B; fat(a,s,y,lambda n,x: (0,-(y+12)*max(0,1-(p-n*1.1)/9)**2+(-2.4*np.exp(-t/5)*abs(np.cos(t*.5)) if (t := p-n*1.1-9) > 0 else 0),True),Y,R,p*.35,p)
    if not first and p//8%2 == 0: text(a,'PRESS FIRE',44,Y)
    q = p%16/16; ball(a,-8+p*3.05,56-13*4*q*(1-q),5,p*.5); return a
SHOT = {}
def picture(p):
    if p < BAR: return card(p,True)
    if p >= START[-1]: return card(p-START[-1],False)
    n = (p-BAR)//LONG
    if n not in SHOT: SHOT.clear(); SHOT[n] = Shot(n)
    return SHOT[n].picture(p-START[n])
def css(p): n = (p-BAR)//LONG; return 1 if BAR <= p < START[-1] and SHOTS[n][0] in (9,10,11) else 0
# ---------------------------------------------------------------- the sound: the title's instruments, and what the marble does
MEL = ['0..2..4...3.2...','3..4..5...4.3...','4..2..0...2.4...','5..4..3...2.1...']; BEAT = ['K...h.h.K...h...','K...h.h.K.K.h.h.']; BASS = ['C.....C.G.....C.','A.....A.E.....A.','F.....F.c.....F.','G.....G.d.....G.']
def bars():
    o = [('0.2.4.5.6...4...','K...K...K.K.K.K.','C.......G.......','....d..b....d...')]
    for n in range(len(SHOTS)):
        for h in (0,1): k = (n*2+h)%4; o.append((MEL[k] if h == 0 or n%3 else '................',BEAT[h],BASS[k],'................'))
    return o+[('0.1.2.3.4.5.6...','K...K...K...K...','C.....C.C.......','..d..b..d.......')]
def sound(t):
    ev = [(START[n]+k,w,h) for n in range(len(SHOTS)) for k,w,h in json.load(open('build/guide.json'))[n]]
    def more(tone,noise,chink,P,A,Bv):
        for q,(p,w,h) in enumerate(ev):
            u = P(p)
            if w == 'chink': chink(u,[2637,2349,2093,2794][q%4],.45+.55*h)
            if w == 'splash': noise(A,u,.20,6500,.95); tone(Bv,u+.03,.12,lambda q: 240+2600*q,lambda q: .7*np.exp(-q/.08)); tone(Bv,u+.20,.07,lambda q: 420*2.2**(q/.07),lambda q: .7*np.exp(-q/.06)); tone(Bv,u+.31,.06,lambda q: 640*2.2**(q/.06),lambda q: .6*np.exp(-q/.05))
            if w == 'squelch': tone(Bv,u,.16,lambda q: 190-750*q,lambda q: .9*np.exp(-q/.12)); noise(A,u,.07,2600,.7); tone(Bv,u+.18,.08,lambda q: 130+2200*q,lambda q: .7*np.exp(-q/.07))
            if w == 'boing': tone(A,u,.30,lambda q: 150+620*(1-np.exp(-q/.09))+45*np.sin(q*90),lambda q: .85*np.exp(-q/.16))
            if w == 'bubble': f = [330,430,560,390,700][q%5]*(1. if h == 1 else .7); tone(Bv,u,.055,lambda q,f=f: f*2.3**(q/.055),lambda q: .75*np.sin(np.pi*np.clip(q/.055,0,1))**.6)
            if w == 'drip': f = [950,1250,1100][q%3]; tone(Bv,u,.055,lambda q,f=f: f*(1+1.4*np.clip(q/.05,0,1)**2),lambda q: .7*np.exp(-q/.03))
        for n,(sec,t0,name,_,_) in enumerate(SHOTS):
            if n: noise(A,P(START[n]),.05,12000,.5)
            if name == 'PIPES': tone(A,P(START[n+1]-10),10*chimes.PIC,lambda q: 1700*np.exp(-q/.22),lambda q: .5+0*q)
    keep = chimes.BARS, chimes.N, chimes.FALL, chimes.MORE; chimes.BARS, chimes.N, chimes.FALL, chimes.MORE = bars(), N, None, more; y = chimes.render(t); chimes.BARS, chimes.N, chimes.FALL, chimes.MORE = keep; return y
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'join':
        np.save('build/guide.npy',np.concatenate([np.load(f'build/gf{i}.npy') for i in range(8)])); [os.remove(f'build/gf{i}.npy') for i in range(8)]
    elif k == 'events': json.dump([[(int(a),b,float(c)) for a,b,c in Shot(n).ev] for n in range(len(SHOTS))],open('build/guide.json','w'))
    elif k == 'sheet':
        from PIL import Image; import course; K = [int(x) for x in sys.argv[3:]]; S = Image.new('RGB',(4*390,(len(K)+3)//4*292))
        for i,p in enumerate(K): S.paste(Image.fromarray((course.PAL1 if css(p) else course.PAL)[picture(p)].repeat(9,0).repeat(6,1)[::2,::2]),(i%4*390,i//4*292))
        S.save(sys.argv[2])
    elif k == 'wav':
        import wave; t = np.arange(int(N*chimes.PIC*chimes.FS))/chimes.FS; y = sound(t); g = np.arange(int(N*chimes.PIC*44100))/44100; c = np.r_[0,np.cumsum(y)]/chimes.FS; e = np.r_[t,t[-1]+1/chimes.FS]; v = np.diff(np.interp(np.r_[g,g[-1]+1/44100],e,c))*44100
        w = wave.open(sys.argv[2],'wb'); w.setparams((1,2,44100,0,'NONE','')); w.writeframes((v*15000).astype('<i2').tobytes()); w.close(); print('%.1f s' % (N*chimes.PIC))
    else: k = int(k); np.save(f'build/gf{k}.npy',np.array([picture(p) for p in range(N*k//8,N*(k+1)//8)],np.uint8))
