"""Concept renderer for the marble course game: a course of square cells (flat, sloped, or moving), pictured from a camera on a rail, in the VZ's
   128 x 56 dots and 4 colours.  Lengths are in marble radii.  x runs down the screen to the right, y down to the left."""
import numpy as np
W, H = 128, 56
G, Y, B, R = 0, 1, 2, 3
PAL = np.array([[27,203,24],[238,236,82],[42,38,204],[190,28,20]], np.uint8)
import os
SEC = int(os.environ.get('SECTION', '0'))                   # 0-17 the sections (three a course), 18 home, 99 the title
TITLE = SEC == 99; COURSE = min(SEC//3, 6)
C, SCALE, DIST, ELEV, PHASES, VOID, CY = 3.0, 6.4, 110., 43., 16, -99., 27
NX, NY = (22, 29) if not TITLE else (43, 9)
# ---------------------------------------------------------------- curves: a cell's floor is a height + a curve along x + a curve along y
def _p(f): return np.array([f(u/16) for u in range(49)], float)      # 49 heights across a cell of 3 radii
P = {'-': _p(lambda u: 0*u), 'd': _p(lambda u: -.5*u), 'u': _p(lambda u: .5*u), 'k': _p(lambda u: u*u/6)}      # flat, down, up, a jump
for _k in range(4): P['b%d' % _k] = _p(lambda u: (u+3*_k-6)**2/12); P['m%d' % _k] = _p(lambda u: 2-(u+3*_k-6)**2/18)      # hollow and hump, 4 cells wide
for _k in range(6): P['c%d' % _k] = _p(lambda u: (u+3*_k-9)**2/18)   # hollow, 6 wide
for _k in range(2): P['g%d' % _k] = _p(lambda u: (u+3*_k-3)**2/6); P['w%d' % _k] = _p(lambda u: .5-.5*np.cos((u+3*_k)*np.pi/3))      # gutter and wave, 2 wide
PN = list(P); PT = np.array([P[n] for n in PN]); PI = {n: k for k,n in enumerate(PN)}; FLAT = 0
WATER, GOO, ICE, BXP, BXN, BYP, BYN, BOING = 1, 2, 3, 4, 5, 6, 7, 8  # what a floor is made of (the program's numbers); 0 plain
h0 = np.full((NX,NY), VOID); sx = np.zeros((NX,NY)); sy = np.zeros((NX,NY)); kind = np.zeros((NX,NY), int)
px_ = np.zeros((NX,NY), int); py_ = np.zeros((NX,NY), int); mat = np.zeros((NX,NY), int)
# kind: 1 chequers, 2 piston, 3 sinking floor, 4 a letter, 5 lift, 6 gate, 7 pane that comes and goes, 8 swell
MOVING = (2,3,5,6,7,8)
def rect(x0,y0,x1,y1,h,dx=0.,dy=0.,k=0,m=0,px=None,py=None):          # height at the corner (x0,y0); dx, dy = rise per cell; px, py = curves, repeated
    n = lambda d: PI['d' if d<0 else 'u' if d>0 else '-']
    for i in range(x0,x1+1):
        for j in range(y0,y1+1):
            h0[i,j] = h+(i-x0)*dx+(j-y0)*dy; sx[i,j] = dx; sy[i,j] = dy; kind[i,j] = k; mat[i,j] = m
            px_[i,j] = PI[px[(i-x0)%len(px)]] if px else n(dx); py_[i,j] = PI[py[(j-y0)%len(py)]] if py else n(dy)
HOLL4, HOLL6, HUMP, GUT, WAVE = ['b0','b1','b2','b3'], ['c%d' % k for k in range(6)], ['m0','m1','m2','m3'], ['g0','g1'], ['w0','w1']
def bowl(x0,y0,n,h,open='',m=0):                            # h = its bottom; open: the sides (+x -x +y -y) where the hollow goes on as a half-pipe
    q = HOLL4 if n==4 else HOLL6; a = list(q); b = list(q); half = n//2
    if '+x' in open: a[half:] = ['-']*half
    if '-x' in open: a[:half] = ['-']*half
    if '+y' in open: b[half:] = ['-']*half
    if '-y' in open: b[:half] = ['-']*half
    rect(x0,y0,x0+n-1,y0+n-1,h,m=m,px=a,py=b)
    for i,cx in ((0,'-x'),(n-1,'+x')):
        for j,cy in ((0,'-y'),(n-1,'+y')):
            if cx in open or cy in open: continue
            h0[x0+i,y0+j] = VOID
def dome(x0,y0,h,m=0):                                      # 4 x 4; h = its foot
    rect(x0,y0,x0+3,y0+3,h-2,m=m,px=HUMP,py=HUMP)
    for i in (0,3):
        for j in (0,3): h0[x0+i,y0+j] = VOID
def wall(x0,y0,x1,y1,h): rect(x0,y0,x1,y1,h+3)
BEETLES = []                                                # (from, to, floor): there and back in one cycle; or (middle, how far, floor, 'flail'[, where it starts]): round
ANTI = False; HINT = ''; CSS = 0; BOT = None; CHEQ = False
if SEC < 18: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'levels.py'),encoding='utf-8').read())
elif not TITLE: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'levels.py'),encoding='utf-8').read())
if TITLE:                                                   # ---- the title: letters that rise and fall
    C, SCALE, DIST, ELEV, CY = 3.0, 1.98, 330., 52., 13
    for n,rows in enumerate(['1E11111E101010','1010101010101F','1111111111110E','111B1515111111','111B1515111111','1F10101E10101F','1F040404040404']):
        for j in range(7):
            for i in range(5):
                if int(rows[j*2:j*2+2],16)>>(4-i)&1: h0[1+n*6+i,1+j] = 20.; kind[1+n*6+i,1+j] = 4
    EXIT = (0,0); PIPE = False; WAY = [(21.5,4.5,90),(21.6,4.5,90)]; SAFE = []
VIEW = globals().get('VIEW',[]); SWING = 1.7
BEETLES = [b if len(b) > 3 else (tuple((np.array(b[0])*.92+np.array(b[1])*.08).tolist()),tuple((np.array(b[1])*.92+np.array(b[0])*.08).tolist()),b[2]) for b in BEETLES]      # a beetle leaves a little room at the ends of its way
WAY = np.array(WAY, float); BELT = (mat>=BXP)&(mat<=BYN)
def heights(ph):                                            # each cell's height at a phase of the machinery
    h = h0.copy(); t = 2*np.pi*ph/PHASES
    for i,j in zip(*np.where((kind>1)&(h0>VOID))):
        k = kind[i,j]
        if k == 2: d = max(0, 3.6*np.sin(t-(i-13)*np.pi/2-(j-14)*np.pi/4))
        elif k == 3: d = -max(0, 4.2*np.sin(t-(i-16)*np.pi*2/3))
        elif k == 4: d = 6*np.sin(t-(i//6)*np.pi*2/7)
        elif k == 5: d = 4.5*np.clip(.5-.75*np.cos(t),0,1)
        elif k == 6: d = 4.5 if (ph+8*(j%2)+8*(i%2))%16 < 7 else 0
        elif k == 7:
            if (ph-3*(i+j))%16 < 6: h[i,j] = VOID; continue
            d = 0
        elif k == 8: d = 1.*np.sin(t-(i+j)*np.pi/3)
        h[i,j] += np.round(d*4)/4
    return h
HT = [heights(p) for p in range(PHASES)]
def beetles(ph):                                            # where each is: x, y, floor, which way it goes (a unit vector), legs
    out = []
    for b in BEETLES:
        if len(b) > 3:
            (ax,ay),r,z = b[:3]; a = 2*np.pi*(ph/PHASES+(b[4] if len(b)>4 else 0)); out.append((ax*C+r*np.cos(a),ay*C+r*np.sin(a),z,-np.sin(a),np.cos(a),-1)); continue
        (ax,ay),(bx,by),z = b; q = .5-.5*np.cos(2*np.pi*ph/PHASES); d = np.array([bx-ax,by-ay]); d = d/np.hypot(*d)*(1 if 0<=ph<8 else -1); out.append(((ax+(bx-ax)*q)*C,(ay+(by-ay)*q)*C,z,d[0],d[1],ph%4))
    return out
def curve(p, u):                                            # height of curve p at u (0-3) into the cell
    if not np.any(p): return np.zeros(np.broadcast(p,u).shape)
    q = np.clip(np.asarray(u,float),0,3)*16; k = np.minimum(q.astype(int),47); return PT[p,k]*(1-(q-k))+PT[p,k+1]*(q-k)
def surf(i, j, x, y, ph):                                   # cell (i,j)'s floor at (x,y), or at its nearest edge
    ok = (i>=0)&(i<NX)&(j>=0)&(j<NY); i = np.clip(i,0,NX-1); j = np.clip(j,0,NY-1); h = HT[ph][i,j]
    return np.where(ok&(h>VOID), h+curve(px_[i,j],x-i*C)+curve(py_[i,j],y-j*C), VOID)
def ground(x, y, ph):                                       # height of the floor under a point
    x = np.asarray(x,float); y = np.asarray(y,float); return surf(np.floor(x/C).astype(int),np.floor(y/C).astype(int),x,y,ph)
# ---------------------------------------------------------------- the rail: where the camera looks, and from which side
def rail(step=.35):
    p = WAY[:,:2]*C; u = np.r_[0, np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t = np.arange(0,u[-1],.05); q = np.stack([np.interp(t,u,WAY[:,k]*(C if k<2 else 1)) for k in range(3)],1)
    z = ground(q[:,0],q[:,1],0); v = z>VOID; z = np.interp(t,t[v],z[v]); k = np.hanning(161); k /= k.sum()
    q = np.c_[q,z]; q = np.stack([np.convolve(np.pad(q[:,c],80,'edge'),k,'valid') for c in range(4)],1)
    s = np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; return np.stack([np.interp(np.arange(0,s[-1],step),s,q[:,c]) for c in range(4)],1)
RAIL = rail(); NCAM = len(RAIL)
# ---------------------------------------------------------------- the zooming camera: VIEW in levels.py says, for places on the way (in cells), how close, how far ahead (radii) it looks, and how much further round it stands
LOOK = RAIL.copy(); ZOOM = np.ones(NCAM)
if VIEW:
    _at = [int(((RAIL[:,0]-v[0]*C)**2+(RAIL[:,1]-v[1]*C)**2).argmin()) for v in VIEW]; assert _at == sorted(set(_at)), _at; _k = np.hanning(27)[1:-1]; _k /= _k.sum()
    _z,_a,_r = [np.convolve(np.pad(np.interp(np.arange(NCAM),_at,[v[c] for v in VIEW]),12,'edge'),_k,'valid') for c in (2,3,4)]
    ZOOM = np.exp(_z*0+np.log(_z)); _n = np.clip(np.arange(NCAM)+_a/.35,0,NCAM-1); LOOK = np.stack([np.interp(_n,np.arange(NCAM),RAIL[:,c]) for c in range(4)],1); LOOK[:,2] = 45+SWING*(RAIL[:,2]+_r-45)      # (45 is square on to the stick)
def width(n):                                               # how wide the floor is across the way (radii); a wall is as good as more floor
    x,y = RAIL[n,:2]; g = float(ground(x,y,0)); d = RAIL[min(n+3,NCAM-1),:2]-RAIL[max(n-3,0),:2]; d = d/max(np.hypot(*d),1e-6); w = 0
    if g <= VOID: return 0.
    for s in (1,-1):
        k, h = 0, g
        while k < 20:
            k += .25; e = float(ground(x-d[1]*k*s,y+d[0]*k*s,0))
            if e < h-1: break
            if e > h+2: k = 20; break
            h = e
        w += k
    return w
def calm(a, still, held, free):                             # the nearest curve to a that hardly changes where "still" is set, and only gently elsewhere
    k = np.where(still[1:]|still[:-1],held,free).astype(float); M = np.diag(1+np.r_[k,0]+np.r_[0,k])-np.diag(k,1)-np.diag(k,-1); return np.linalg.solve(M,a)
if VIEW:                                                    # on a narrow path the camera does not turn at all; it swings where there is room
    NARROW = np.convolve([width(n) < 8 for n in range(NCAM)],np.ones(13),'same') > .5
    LOOK[:,2] = np.convolve(np.pad(calm(LOOK[:,2],NARROW,1e6,250),5,'edge'),np.hanning(13)[1:-1]/np.hanning(13).sum(),'valid'); ZOOM = np.exp(calm(np.log(ZOOM),NARROW,40,10))
    for c in (0,1,3): LOOK[:,c] = RAIL[:,c]+calm(LOOK[:,c]-RAIL[:,c],NARROW,400,40)
def keep():                                                 # every floor the marble can be on while the camera is here must be on the screen: move over, and if that is not enough, back off
    global ZOOM
    X,Y_ = np.meshgrid(np.arange(.5,NX*C),np.arange(.5,NY*C),indexing='ij'); g = np.max([ground(X,Y_,p) for p in (0,5,11)],0); m = g > VOID; p = np.c_[X[m],Y_[m],g[m]+1]
    fly = ground(RAIL[:,0],RAIL[:,1],0) <= VOID; p = np.r_[p,np.c_[RAIL[fly][:,:2],RAIL[fly][:,3]+5]] if fly.any() else p; at = np.concatenate([((q[:,None,:2]-RAIL[None,:,:2])**2).sum(-1).argmin(1) for q in np.array_split(p,8)]); e = np.radians(ELEV); k = np.hanning(15)[1:-1]; k /= k.sum()
    smooth = lambda v: np.convolve(np.pad(v,6,'edge'),k,'valid')
    for go in range(6):
        mv = np.zeros((NCAM,2)); zm = ZOOM.copy()
        for n in range(NCAM):
            q = p[abs(at-n) <= 4]; a = np.radians(LOOK[n,2]); s = SCALE*ZOOM[n]; r = np.array([np.sin(a),-np.cos(a),0]); u = np.array([-np.sin(e)*np.cos(a),-np.sin(e)*np.sin(a),np.cos(e)])
            if not len(q): continue
            v = (q-LOOK[n,[0,1,3]]); far = 1+v@np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])/DIST; x = v@r*s/2*far; y = v@u*s/3*far; big = max(np.ptp(x)/121,np.ptp(y)/49)
            if big > 1: zm[n] = max(min(ZOOM[n],1.25),ZOOM[n]/big)
            dx = max(0,x.max()-60)-max(0,-60-x.min()) if np.ptp(x) < 121 else (x.max()+x.min())/2; dy = max(0,y.max()-24)-max(0,-25-y.min()) if np.ptp(y) < 49 else (y.max()+y.min())/2
            mv[n] = r[:2]*dx*2/s-np.array([np.cos(a),np.sin(a)])*dy*3/s/np.sin(e)
        zm = np.array([zm[max(0,n-2):n+3].min() for n in range(NCAM)]); ZOOM = np.minimum(ZOOM,smooth(zm)) if go < 5 else ZOOM
        mv = np.stack([smooth(mv[:,c]) for c in (0,1)],1); LOOK[:,:2] += mv
ZOOM0 = ZOOM.copy()
if VIEW: keep()
NEAR = 1.                                                   # how close the picture being drawn is
class Cam:
    def __init__(s, n):
        x,y,az,z = LOOK[n]; s.s = SCALE*ZOOM[n]; a, e = np.radians(az), np.radians(ELEV); s.f = np.array([-np.cos(e)*np.cos(a),-np.cos(e)*np.sin(a),-np.sin(e)])
        s.r = np.array([-np.sin(a),np.cos(a),0.])*-1; s.u = np.cross(s.f,s.r); s.e = np.array([x,y,z])-s.f*DIST
    def project(s, p): v = np.asarray(p,float)-s.e; k = s.s*DIST/(v@s.f); return 64+v@s.r*k/2, CY-v@s.u*k/3
    def rays(s, X, Y_): return s.f+((X-64)*2/s.s/DIST)[...,None]*s.r+((CY-Y_)*3/s.s/DIST)[...,None]*s.u
def cuts(p): return [0,48] if PN[p] in '-du' else list(range(0,49,8))
def faces(ph):                                              # flat pieces: (0 top, 1 the side to +x, 2 the side to +y; cell; four corners)
    h = HT[ph]; out = []
    for i in range(NX):
        for j in range(NY):
            if h[i,j] == VOID: continue
            X = PT[px_[i,j]]; Q = PT[py_[i,j]]; b = h[i,j]; x = i*C; y = j*C; U = cuts(px_[i,j]); V = cuts(py_[i,j])
            for a0,a1 in zip(U,U[1:]):
                for b0,b1 in zip(V,V[1:]): out.append((0,i,j,np.array([(x+a0/16,y+b0/16,b+X[a0]+Q[b0]),(x+a1/16,y+b0/16,b+X[a1]+Q[b0]),(x+a1/16,y+b1/16,b+X[a1]+Q[b1]),(x+a0/16,y+b1/16,b+X[a0]+Q[b1])])))
            for t,ii,jj in ((1,i+1,j),(2,i,j+1)):
                n = h[ii,jj] if ii<NX and jj<NY else VOID; mine = b+(X[48]+Q if t==1 else Q[48]+X); oth = None if n==VOID else n+(PT[px_[ii,jj]][0]+PT[py_[ii,jj]] if t==1 else PT[py_[ii,jj]][0]+PT[px_[ii,jj]])
                W_ = V if t==1 else U
                if oth is not None and (t==1 and py_[i,j]!=py_[ii,jj] or t==2 and px_[i,j]!=px_[ii,jj]): W_ = list(range(0,49,8))
                for c0,c1 in zip(W_,W_[1:]):
                    p,q = ((x+3,y+c0/16,mine[c0]),(x+3,y+c1/16,mine[c1])) if t==1 else ((x+c0/16,y+3,mine[c0]),(x+c1/16,y+3,mine[c1]))
                    if t==2: p,q = q,p
                    lo = [p[2]-14, q[2]-14] if oth is None else ([oth[c0],oth[c1]] if t==1 else [oth[c1],oth[c0]])
                    if p[2] > lo[0]+.01 or q[2] > lo[1]+.01: out.append((t,i,j,np.array([p,q,(*q[:2],min(lo[1],q[2])),(*p[:2],min(lo[0],p[2]))])))
    return out
FACES = [None]*PHASES
RIM = 2.2                                                   # a drop of this much gets a bright edge: every block does, so what is behind it reads as behind
SUN = np.array([-.75,.3,1.0])
STILL = [None, None]                                        # the faces that never move; and where they were last seen
def moving_faces(ph):
    if STILL[0] is None:
        for p in range(PHASES): FACES[p] = faces(p)
        k = lambda f: (*f[:3],f[3].tobytes()); same = set.intersection(*[set(map(k,f)) for f in FACES]); STILL[0] = [f for f in FACES[0] if k(f) in same]; STILL.append([[f for f in F if k(f) not in same] for F in FACES])
    return STILL[2][ph]
def trace(n, ph, ss=3):                                     # -> per sample: distance, face type, cell, position
    global NEAR
    cam = Cam(n); w, hh = W*ss, H*ss; NEAR = ZOOM[n]
    if TITLE: FACES[ph] = FACES[ph] or faces(ph); T = np.full((hh,w),1e9); K = np.full((hh,w),9); I = np.zeros((hh,w,2),int); paint(cam,FACES[ph],T,K,I,ss)
    else:
        mv = moving_faces(ph)
        if STILL[1] is None or STILL[1][0] != (n,ss): T = np.full((hh,w),1e9); K = np.full((hh,w),9); I = np.zeros((hh,w,2),int); paint(cam,STILL[0],T,K,I,ss); STILL[1] = ((n,ss),T,K,I)
        T,K,I = [a.copy() for a in STILL[1][1:]]; paint(cam,mv,T,K,I,ss)
    gx, gy = np.meshgrid((np.arange(w)+.5)/ss,(np.arange(hh)+.5)/ss); d = cam.rays(gx,gy)
    for b,m in enumerate(beetles(ph)): tt = creature(cam.e,d,m); m = tt<T; T[m] = tt[m]; K[m] = 5+b
    return cam, T, K, I, cam.e+d*np.where(T<1e8,T,0)[...,None], d
def paint(cam, F, T, K, I, ss):
    hh,w = T.shape
    for t,i,j,q in F:
        X, Y_ = cam.project(q); X = X*ss; Y_ = Y_*ss; x0,x1,y0,y1 = max(int(X.min()),0),min(int(X.max())+2,w),max(int(Y_.min()),0),min(int(Y_.max())+2,hh)
        if x0>=x1 or y0>=y1: continue
        gx, gy = np.meshgrid(np.arange(x0,x1)+.5, np.arange(y0,y1)+.5); s = np.sign(np.sum(X*np.roll(Y_,-1)-Y_*np.roll(X,-1))); m = np.ones(gx.shape,bool)
        if s == 0: continue
        for k in range(4): a, b = k, (k+1)%4; m &= ((X[b]-X[a])*(gy-Y_[a])-(Y_[b]-Y_[a])*(gx-X[a]))*s >= -1e-6
        if not m.any(): continue
        nrm = np.cross(q[1]-q[0], q[3]-q[0]) if t==0 else np.array([1.,0,0] if t==1 else [0,1.,0]); d = cam.rays(gx/ss,gy/ss); tt = nrm@(q[0]-cam.e)/(d@nrm)
        m &= tt < T[y0:y1,x0:x1]; T[y0:y1,x0:x1][m] = tt[m]; K[y0:y1,x0:x1][m] = t; I[y0:y1,x0:x1][m] = (i,j)
def creature(e, d, m):                                      # how far along each ray: a beetle is a flattened ball, longer the way it goes; a flail a big round one
    x,y,z,ux,uy,leg = m; A = np.array([[ux/2.2,uy/2.2,0],[-uy/1.6,ux/1.6,0],[0,0,1/1.5]]) if leg>=0 else np.eye(3)/1.7
    o = A@(e-np.array([x,y,z+(.25 if leg>=0 else 1.7)])); q = d@A.T; bb = q@o; dd = (q*q).sum(-1); D = bb*bb-dd*(o@o-1); t = np.where(D>0,(-bb-np.sqrt(np.maximum(D,0)))/dd,1e9); return np.where(t>0,t,1e9)
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def floor_colours(i, j, x, y, ph, dith):                    # what the top of a cell looks like: x, y in radii
    fx, fy = x/C-i, y/C-j; chk = (i+j)%2==0; sl = sx[i,j]+sy[i,j]; k = kind[i,j]; m = mat[i,j]; curved = (px_[i,j]>2)|(py_[i,j]>2); G2 = lambda a,b: np.where((np.floor(fx*a)+np.floor(fy*b))%2==0,True,False)
    if COURSE == 1:                                         # planks, with nails
        pl = (np.floor(fy*2)+i)%2==0; flat = np.where(pl, G, np.where(dith<.4,B,G)); flat = np.where((abs(fx-.5)<.09)&pl&(j%2==0), B, flat)
        down = np.where((np.where(sx[i,j]!=0,fx,fy)*2)%1<.5, Y, np.where(dith<.3, Y, G))
    elif COURSE == 3:                                       # tiles
        ln = (fx%.5<.07)|(fy%.5<.07); flat = np.where(ln, Y, np.where(chk, G, np.where(dith<.2, Y, G))); down = np.where(ln, B, np.where(dith<.5, Y, G))
    elif COURSE == 4:                                       # triangles
        tr = (fx+fy<1)==chk; flat = np.where(tr, G, np.where(dith<.4, B, G)); down = np.where(((fx if 0 else np.where(sx[i,j]!=0,fx,fy))*3)%1<.35, Y, np.where(dith<.4, Y, G))
    elif COURSE == 5:                                       # night: dark slabs with a bright seam
        ln = (fx<.06)|(fy<.06); flat = np.where(ln, G, np.where(dith<np.where(chk,.35,.6), B, G)); down = np.where(((fx+fy)*2)%1<.3, Y, np.where(dith<.5, B, G))
    else: flat = np.where(chk, G, np.where(dith<.27, B, G)); down = np.where(chk, Y, np.where(dith<.5, Y, G))
    c = np.where(sl!=0, down, flat)
    if curved.any():                                        # bands along the curve, and light from the left
        e = .1; n = curve(px_[i,j],x-i*C+e)-curve(px_[i,j],x-i*C-e), curve(py_[i,j],y-j*C+e)-curve(py_[i,j],y-j*C-e); li = np.clip(.42+1.1*n[0]/(2*e)*1.-.75*n[1]/(2*e)*-1*.6,0,1)
        g = G2(2,2) if COURSE != 3 else ~((fx%.5<.08)|(fy%.5<.08)); cc = np.where(g, np.where(dith<li*.55-.1, Y, G), np.where(dith<.62-li*.5, B, np.where(dith<li*.5-.05, Y, G))); c = np.where(curved, cc, c)
    c = np.where((k==2)|(k==3)|(k==8), np.where(chk, R, np.where(dith<.5,R,Y)), c)
    c = np.where((k==5), np.where((abs(fx-.5)<.32)&(abs(fy-.5)<.32), np.where(abs(fx-.5)+abs(fy-.5)<.3,Y,R), Y), c)
    c = np.where((k==6), np.where(((fx+fy)*3)%1<.5, R, B), c)
    c = np.where(k==7, np.where((fx<.12)|(fy<.12)|(fx>.88)|(fy>.88), Y, np.where(abs(fx-fy)<.1, G, np.where(dith<.5, Y, B))), c)
    p = ph/PHASES
    r = np.sin(x*.9+y*.3+1.2*np.sin(y*.7)+2*np.pi*p); c = np.where(m==WATER, np.where(r>.93, G if COURSE==3 else Y, np.where(dith<.1+.2*r, G, B)), c)
    q = np.sin(x*1.1+1.3*np.sin(y*.8))*np.sin(y*1.2+np.sin(x*.7)); c = np.where(m==GOO, np.where(q>.5, np.where(dith<.45,R,Y), Y), c)
    w = i*5+j*3; cx = (i+.5+.12*(w%3-1))*C; cy = (j+.5+.12*(w%5-2)/2)*C; d = np.hypot(x-cx,y-cy); a = ((ph+w*3)%PHASES+.5)/PHASES      # bubbles in the goo swell and burst; rings spread on the water, where drips fall
    r = .45+.95*np.minimum(a/.7,1); on = (m==GOO)&(w%4!=1); hi = np.hypot(x-cx+r*.35,y-cy-r*.1)<r*.38; b = on&(a<.75)
    c = np.where(b&(d<r+.4), np.where(d>r-.05, B, np.where(hi, Y, G)), c); c = np.where(on&(a>=.75)&(a<.9)&(abs(d-1.6)<.22), B, c)
    c = np.where((m==WATER)&(w%4==0)&(a<.75), np.where((abs(d-.3-a*2.4)<.2)|((a<.2)&(d<.4)), G if COURSE==3 else Y, np.where(d<.3+a*2.4, B, c)), c)
    q = (x*.8+y*.35)%4.; c = np.where(m==ICE, np.where(q<.45, G, np.where(((x*.35-y*.9)%5.<.3), B, np.where(dith<.75, Y, G))), c)
    for a,(u,w) in ((BXP,(fx,fy)),(BXN,(-fx,fy)),(BYP,(fy,fx)),(BYN,(-fy,fx))): v = ((u+abs(w-.5)-2*p)*2)%1; c = np.where(m==a, np.where((w<.09)|(w>.91), Y, np.where(v<.42, Y, np.where(dith<.6,B,R))), c)
    d = np.hypot(fx-.5,fy-.5); c = np.where(m==BOING, np.where(d<.16, R, np.where((d*4-2*p)%1<.5, Y, R)), c)
    c = np.where(k==4, Y, c); return np.where(k==1, np.where(G2(2,2), R, Y), c)
def shade(T, K, I, P, d, ph, dith, SS=None):                # colours of a traced picture
    i,j = I[...,0],I[...,1]; h,w = T.shape; x,y,z = P[...,0],P[...,1],P[...,2]; fx, fy = x/C-i, y/C-j; top = K==0; col = np.full((h,w),B)
    if COURSE == 5 and SS:                                  # stars
        az = np.degrees(np.arctan2(d[...,1],d[...,0])); el = d[...,2]/np.hypot(d[...,0],d[...,1]); sky = K==9
        q = np.floor(az*2.2).astype(int); v = np.floor(el*70).astype(int); hsh = (q*7919+v*104729+(q*v)*31)%1009; col = np.where(sky&(hsh<9), np.where(hsh<4,Y,G), B)
    if top.any():                                           # (only where a floor is seen: twice as quick)
        i_,j_,x_,y_,z_,fx,fy,q_ = i[top],j[top],x[top],y[top],z[top],fx[top],fy[top],dith[top]; c = floor_colours(i_,j_,x_,y_,ph,q_)
        sh = np.zeros(len(x_),bool)                         # shadows
        for t in (.6,1.2,1.8,2.4,3.0,3.6): sh |= ground(x_+SUN[0]*t, y_+SUN[1]*t, ph) > z_+SUN[2]*t+.1
        c = np.where(sh&(q_<.5), B, c); e_ = .13*max(1,1/NEAR)            # bright rim where the floor ends
        for m,(ai,aj) in ((fx>1-e_,(1,0)),(fy>1-e_,(0,1)),(fx<e_,(-1,0)),(fy<e_,(0,-1))):
            if m.any(): c[m] = np.where(surf(i_[m]+ai,j_[m]+aj,x_[m],y_[m],ph)+RIM<z_[m], Y, c[m])
        col[top] = c
    side = (K==1)|(K==2); tz = np.zeros((h,w)); tz[side] = surf(i[side],j[side],np.where(K==1,i*C+C,x)[side],np.where(K==2,j*C+C,y)[side],ph); dep = np.clip((tz-z)/14,0,1)*(kind[i,j]!=4)
    s1 = np.where(dith<dep*1.3-.25, B, R); s2 = np.where(dith<np.where(kind[i,j]==4,0,.5+dep*.8), B, R)
    if COURSE == 1: br = ((z%1.5<.3)|((x+y+np.floor(z/1.5)*1.5)%3<.3)); s1 = np.where(br&(dep<.6), B, s1); s2 = np.where(br&(dep<.6), B, s2)
    if COURSE == 4: br = (z%2<.7); s1 = np.where(br&(dith<.8-dep), Y, s1)
    if COURSE == 3: br = ((x+y)%1.5<.3); s1 = np.where(br&(dep<.5), Y, s1)
    gl = side&(kind[i,j]==7); col = np.where(K==1, s1, np.where(K==2, s2, col)); col = np.where(gl, np.where(tz-z<.6, Y, np.where(tz-z<1.2, B, col)), col)
    wetm = np.where(side, mat[i,j], 0); wet = side&((wetm==GOO)|(wetm==WATER))
    if wet.any():                                           # it runs over the edge, and drips
        u = np.where(K==1, y, x); dd = tz-z; k = np.floor(u/1.5).astype(int); v = u/1.5-k-.5; q = k*29+i*13+j*17; a = ((ph+q*7)%PHASES+.5)/PHASES; lip = np.where(wetm==GOO, .7+1.5*np.maximum(0,np.sin(u*2.6+q)), .5)
        col = np.where(wet&(dd<lip), np.where(wetm==GOO, np.where(abs(v)<.12, G, Y), np.where(dith<.5, G, B)), col); far = .9+11*a*a; col = np.where(wet&(q%3>0)&(abs(v)*1.5<.33)&(abs(dd-far)<.55+a*.4), Y if not CSS else G, col)
    if PIPE:                                                # the pipe's mouth
        r = np.hypot(x-EXIT[0]*C, y-EXIT[1]*C); m = top&(r<2.7); col = np.where(m&(r>=2.1), Y, np.where(m, np.where((x+y-(EXIT[0]+EXIT[1])*C<-1.5)&(dith<.6), R, B), col))
        if CHEQ: a = np.floor(np.arctan2(y-EXIT[1]*C,x-EXIT[0]*C)/np.pi*6)%2==0; m = top&(r>=2.7)&(r<4.2); col = np.where(m, np.where(a^(r<3.4), R, Y), col)
    for b,(bx,by,bz,ux,uy,leg) in enumerate(beetles(ph)):
        m = K==5+b
        if leg < 0:                                         # a flail: a ball with a shine, and its chain to the post
            q = np.stack([x-bx,y-by,z-bz-1.7],-1)/1.7; l = q@(np.array([-.55,.25,.8])); st = (np.sin(q[...,0]*7)*np.sin(q[...,1]*7)>.45); col = np.where(m, np.where(l>.8, Y, np.where((l<.1)|st, B, R)), col)
            f = BEETLES[b]; cx,cy = f[0][0]*C,f[0][1]*C; L = f[1]; a = ((x-cx)*(bx-cx)+(y-cy)*(by-cy))/L; o = abs((x-cx)*(by-cy)-(y-cy)*(bx-cx))/L; ch = top&(a>0)&(a<L-1.5)&(o<.35)&(abs(z-bz)<3.2); col = np.where(ch, np.where(a%1.2<.7, R, B), col); r = np.hypot(x-bx-.7,y-by+.3); col = np.where(top&(r<1.7)&(abs(z-bz)<.2)&(dith<.6), B, col); continue
        u = (x-bx)*ux+(y-by)*uy; q = -(x-bx)*uy+(y-by)*ux
        col = np.where(m, np.where((abs(q)<.22)&(u<1.2)|(abs(u-1.2)<.2), B, R), col)
        f = top&(abs(q)<2.6)&(abs(q)>1.0)&(abs(z-bz)<.1)
        for k in (-1,0,1): f2 = f&(abs(u-k*1.3-(.35 if (leg<2)==(k%2==0) else -.35)*np.sign(q))<.27); col = np.where(f2, B, col)
    return col
def render(n, ph, ss=3, buf=False):
    cam,T,K,I,P,d = trace(n,ph,ss); h,w = T.shape; dith = BAYER[(np.arange(h)//ss%4)[:,None],np.arange(w)//ss%4]; col = shade(T,K,I,P,d,ph,dith,ss)
    v = np.stack([(col==q).reshape(H,ss,W,ss).sum((1,3)) for q in (0,1,2,3)],-1); out = v.argmax(-1)
    if BEETLES:                                             # a dark line round each
        bm = (K>=5)&(K<9); q = bm.reshape(H,ss,W,ss).sum((1,3))*2>=ss*ss; e = np.zeros_like(q); e[1:] |= q[:-1]; e[:-1] |= q[1:]; e[:,1:] |= q[:,:-1]; e[:,:-1] |= q[:,1:]; out[e&~q] = B
    return (out, cam, T, d) if buf else out
PAL1 = np.array([[236,236,224],[60,196,200],[196,56,190],[226,116,30]], np.uint8)      # the other four: buff, cyan, magenta, orange
def pil(a,k=1):
    from PIL import Image
    return Image.fromarray((PAL1 if CSS else PAL)[a].repeat(3*k,0).repeat(2*k,1))
