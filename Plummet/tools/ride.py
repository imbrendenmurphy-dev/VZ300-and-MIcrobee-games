"""The ride through the pipe at the end of a section, or of a course: one shot, from the game's own view of the pipe's mouth to its own first view of the next section.

py tools/ride.py R K   films share K (0-7) of ride R (from section R to R+1, 0-17);  R join  -> build/ride R.bin;  R sheet OUT.png
The first DIVE pictures come 16 times over, once for each moment of the machinery round the mouth; from inside the pipe on once is enough.
Unit of picture k: k*16 + phase, then DIVE*16 + k - DIVE.  build.py adds to every picture a piece of the next section's tables and its sound."""
import os, sys, importlib.util
import numpy as np
DIVE, TUBE, OUT = 20, 34, 50; F = DIVE+TUBE+OUT; R_ = 2.1; W, H = 128, 56
def load(sec):
    os.environ['SECTION'] = str(sec); sp = importlib.util.spec_from_file_location('course%d' % sec, os.path.join(os.path.dirname(os.path.abspath(__file__)),'course.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def near(m,x,y): return int(((x-m.RAIL[:,0])**2+(y-m.RAIL[:,1])**2).argmin())
def ease(t): t = np.clip(t,0,1); return t*t*(3-2*t)
def exitcam(m): return near(m,m.EXIT[0]*m.C,m.EXIT[1]*m.C)
def startcam(m):                                                          # as come_back in main.asm finds it: from a map of spots 2 radii wide, halved and doubled
    x,y = (np.floor(np.array(m.SAFE[0])*m.C/2)*2+1); return near(m,x,y)//2*2
class Ride:
    def __init__(s, r):
        s.A, s.B = load(r), load(r+1); A,B = s.A,s.B; ra = A.LOOK[exitcam(A)]; rb = B.LOOK[startcam(B)]; s.la,s.lb = 704*A.ZOOM[exitcam(A)],704*B.ZOOM[startcam(B)]; s.ra, s.rb = ra, rb
        # ---- the pipe: straight down, a bend, half a turn, and out towards where the camera will end
        ds = .25; L1,L2,L3,L4 = 14,10,24,7; u = np.arange(0,L1+L2+L3+L4,ds); s.ds = ds; s.L = u[-1]
        pit = np.interp(u,[0,L1,L1+L2,L1+L2+L3,L1+L2+L3+L4],[90,90,28,16,12]); turn = (rb[2]+180-ra[2]-0)%360; turn = turn-360 if turn > 270 else turn
        yaw = ra[2]+180+turn*ease((u-L1-L2*.7)/(L3+L2*.3)); s.pit, s.yaw = pit, yaw; p,y = np.radians(pit),np.radians(yaw); d = np.stack([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),-np.sin(p)],1)
        c = np.r_[np.zeros((1,3)),np.cumsum(d*ds,0)[:-1]]; s.d = d; x,yy = np.array(B.SAFE[0])*B.C; s.rest = np.array([x,yy,float(B.ground(x,yy,0))+1]); s.out = s.rest-np.r_[d[-1,:2]/np.hypot(*d[-1,:2])*19,-17.]
        s.c = c-c[-1]+s.out; s.toA = np.array([A.EXIT[0]*A.C,A.EXIT[1]*A.C,float(A.ground(A.EXIT[0]*A.C-.1,A.EXIT[1]*A.C-.1,0))])-s.c[0]
    def at(s, u): i = np.clip(u/s.ds,0,len(s.c)-1.001); k = int(i); return s.c[k]+(s.c[k+1]-s.c[k])*(i-k)+(s.d[0]*min(u,0))
    def ang(s, u): i = np.clip(u/s.ds,0,len(s.c)-1); return np.interp(i,np.arange(len(s.c)),s.pit), np.interp(i,np.arange(len(s.c)),s.yaw)
    def run(s, k):                                                        # how far along the pipe the marble is
        v = s.L/(TUBE+DIVE*.5); return -1+.055*k*k if k < 11 else (-1+.055*121)+(s.L-(-1+.055*121))*(k-11)/(DIVE+TUBE-11)
    def marble(s, k):
        T0 = DIVE+TUBE
        if k <= T0:
            u = s.run(k); p,y = s.ang(u); q = s.at(u); d = s.d[int(np.clip(u/s.ds,0,len(s.d)-1))]; dn = np.array([0,0,-1.])-d*(-d[2]); a = (s.ang(u+2)[1]-s.ang(u-2)[1])/18; side = np.cross(d,[0,0,1.]); o = dn*1.0+side*a*(1 if 1 else 0); n = np.hypot(np.hypot(o[0],o[1]),o[2]); return q+o/max(n,1e-6)*min(n,1)*1.0
        t = k-T0; q0 = s.marble(T0); n = 15
        if t < n: q = q0+(s.rest-q0)*t/n; h = s.out[2]-s.rest[2]; q[2] = q0[2]+(s.rest[2]-q0[2])*(t/n)+7.*4*(t/n)*(1-t/n)*.5; return q
        q = s.rest.copy()
        for a,b,h in ((n,n+8,3.2),(n+8,n+13,1.2),(n+13,n+16,.4)):
            if a <= t < b: w = (t-a)/(b-a); q[2] += 4*h*w*(1-w)
        return q
    def cam(s, k):                                                        # -> eye, elevation, azimuth, how long the lens is; B's world
        lens = 50.; gap = 3.3; T0 = DIVE+TUBE
        if k < DIVE:                                                      # from the game's view down into the mouth
            t = ease(k/(DIVE-1)); m = s.marble(k); tg = (np.r_[s.ra[:2],s.ra[3]]-s.toA)*(1-ease(k/9))+m*ease(k/9); e = 43+(90-43)*ease(k/(DIVE-5)); a = s.ra[2]; D = 110*(gap/110)**t; f = s.la*(lens/s.la)**t
            return s.eye(tg,e,a,D),e,a,f
        cu = s.run(k)-gap if k <= T0 else s.run(T0)-gap+(k-T0)*1.2
        if k <= T0+5: p,y = s.ang(cu+gap*.7); return s.at(cu),p,y-180,lens
        k0 = T0+5; t = (k-k0)/(F-1-8-k0); w = ease(t); p,y = s.ang(s.L); e0 = s.at(s.run(T0)-gap+5*1.2); m = s.marble(k); m0 = s.marble(k0)      # out, and round
        tg = m*(1-w)+np.r_[s.rb[:2],s.rb[3]]*w; D0 = np.linalg.norm(m0-e0); f0 = -(e0-m0)/D0; pe = np.degrees(np.arcsin(-f0[2])); ya = np.degrees(np.arctan2(-f0[1],-f0[0])); a1 = s.rb[2]; da = (a1-ya)%360
        e = pe+(43-pe)*w; a = ya+da*w; D = D0*(110/D0)**ease(t*1.05); f = lens*(s.lb/lens)**(ease(t*1.05)*.45+.55*ease(t*1.9)); return s.eye(tg,e,a,D),e,a,f
    def eye(s, tg, e, a, D): e,a = np.radians(e),np.radians(a); return tg+D*np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    def basis(s, e, a): e,a = np.radians(e),np.radians(a); f = np.array([-np.cos(e)*np.cos(a),-np.cos(e)*np.sin(a),-np.sin(e)]); r = np.array([np.sin(a),-np.cos(a),0.]); return f,r,np.cross(f,r)
    def tube(s, e, d, far):                                               # rays from e -> how far to the pipe's wall, and where that is along it
        n = np.linalg.norm(d,axis=1); d = (d/n[:,None]).astype(np.float32); t = np.full(len(d),.02,np.float32); live = np.arange(len(d)); C = s.c[::2].astype(np.float32); Dd = s.d[::2].astype(np.float32); hit = np.zeros(len(d),bool); S = np.zeros(len(d)); lim = far*n
        C2 = (C*C).sum(1)
        for _ in range(60):
            if not len(live): break
            p = e.astype(np.float32)+d[live]*t[live,None]; i = (C2-2*p@C.T).argmin(1); v = p-C[i]; ax = (v*Dd[i]).sum(1); r = np.sqrt(np.maximum((v*v).sum(1)-ax*ax,0)); sd = abs(r-R_)
            end = ((i == len(C)-1)&(ax>0))|((i == 0)&(ax<0)); sd = np.where(end,np.hypot(sd,ax),sd)-.1; done = sd < .02+.0006*t[live]; hit[live[done]] = True; S[live[done]] = i[done]*s.ds*2+ax[done]; t[live] += np.maximum(sd,.02)*.95; live = live[~done&(t[live]<np.minimum(lim[live],170))]
        P = e+d*t[:,None]; return np.where(hit,t/n,1e9), S, P
    def picture(s, k, ph):
        ss = 2; e,el,az,lens = s.cam(k); f,r,u = s.basis(el,az); w,h = W*ss,H*ss; gx,gy = np.meshgrid((np.arange(w)+.5)/ss,(np.arange(h)+.5)/ss); d = f+((gx-64)*2/lens)[...,None]*r+((27-gy)*3/lens)[...,None]*u; dv = d.reshape(-1,3); m = s.marble(k)
        top = k < DIVE and (e+s.toA)[2] > s.toA[2]+s.c[0][2]+.3; inside = k < DIVE+8 and not top; mod = s.A if top else s.B; e2 = e+s.toA if top else e; dith = mod.BAYER[(np.arange(h)//ss%4)[:,None],np.arange(w)//ss%4]
        T = np.full((h,w),1e9); out = np.full((h,w),2)
        if not inside:                                                    # the course, exactly as the game's pictures are made
            def trace(n,ph,ss_): return s.scene(mod,e2,d,ph,ss)
            mod.NEAR = (s.la if top else s.lb)/704; keep = mod.trace; mod.trace = trace; low,_,T,_ = mod.render(0,ph,ss,True); mod.trace = keep; out = low.repeat(ss,0).repeat(ss,1); T = T.copy()
            if top:
                P = e2+d*np.where(T<1e8,T,0)[...,None]; hole = (np.hypot(P[...,0]-mod.EXIT[0]*mod.C,P[...,1]-mod.EXIT[1]*mod.C)<R_)&(abs(P[...,2]-s.toA[2]-s.c[0][2])<.4)&(T<1e8)
        if (k,) != getattr(s,'tk',None): s.tk = (k,); s.tc = s.tube(e,dv,np.full(len(dv),1e9)) if k < F-6 else (np.full(len(dv),1e9),np.zeros(len(dv)),np.zeros((len(dv),3)))
        tt,S,P = s.tc; tt = tt.reshape(h,w); S = S.reshape(h,w); P = P.reshape(h,w,3)
        n = np.linalg.norm(P-e,axis=2); i = np.clip(S/s.ds,0,len(s.c)-1).astype(int); v = P-s.c[i]; yw = np.radians(s.yaw[i]); sd = np.stack([-np.sin(yw),np.cos(yw),0*yw],-1); a = np.arctan2((v*sd).sum(2),(v*np.cross(sd,s.d[i])).sum(2)); q = np.where(S%5<.7,0.,2.)
        shade = np.clip((n-3)/15,0,1); wall = np.where(q<.9,1,np.where(dith<shade*1.15-.1,2,np.where((np.floor((a/np.pi+S*.03)*4)%2==0)&(dith<.7),2,3))); wall = np.where((q<.9)&(dith<shade*1.4-.6),2,wall)
        outer = (v**2).sum(2)-((v*s.d[i]).sum(2))**2 > R_**2; wall = np.where(outer&(tt<1e8)&(k>DIVE+TUBE),np.where(q<.9,1,np.where(dith<.35,2,3)),wall); wall = np.where((S>s.L-.7)&(k>DIVE),1,wall)
        use = (hole if top else tt < T)&(tt < 1e8) if not inside else np.ones((h,w),bool)
        if top: out = np.where(hole&~(tt<1e8),2,out)
        out = np.where(use,np.where(tt<1e8,wall,2),out); T = np.where(use,tt,T)
        o = e-m; bb = d@o; dd = (d*d).sum(-1); q2 = bb*bb-dd*(o@o-1.); tm = np.where(q2>0,(-bb-np.sqrt(np.maximum(q2,0)))/dd,1e9); near_ = np.where(bb*bb-dd*(o@o-1.32)>0,-bb/dd,1e9)
        vis = (lambda t: t < T+.02) if not top else (lambda t: (t < T+.02)|hole)
        out = np.where((near_<1e8)&vis(near_-1)&(near_>0),2,out); N = o+d*np.where(tm<1e8,tm,0)[...,None]; spin = np.pi*.9+(k*.55); ax = np.array([-np.sin(np.radians(az)),np.cos(np.radians(az)),0.]); b1 = np.cross(ax,[0,0,1.]); x1 = N@b1*np.cos(spin)+N[...,2]*np.sin(spin); x2 = -N@b1*np.sin(spin)+N[...,2]*np.cos(spin)
        lim = -(N@(d.mean((0,1))/np.linalg.norm(d.mean((0,1))))); c = np.where((abs(x1)<.32)|(np.hypot(x2-.75,N@ax)<.45),3,1); c = np.where((lim<.45)&(dith<.6),3,c); c = np.where((lim<.22),2,c); out = np.where((tm<1e8)&(tm>0)&vis(tm),c,out)
        x = np.stack([(out==q).reshape(H,ss,W,ss).sum((1,3)) for q in range(4)],-1); return x.argmax(-1).astype(np.uint8)
    def scene(s, mod, e, d, ph, ss):
        h,w = d.shape[:2]; T = np.full((h,w),1e9); K = np.full((h,w),9); I = np.zeros((h,w,2),int); C = mod.C
        if mod.FACES[ph] is None: mod.FACES[ph] = mod.faces(ph)
        c = d.mean((0,1)); c /= np.linalg.norm(c); wide = np.cos(np.arctan(np.linalg.norm(d[0,0]/(d[0,0]@c)-c))+.02)
        for t,i,j,q in mod.FACES[ph]:
            v = q-e; m_ = v.mean(0); D = np.linalg.norm(m_); rad = np.linalg.norm(q-q.mean(0),axis=1).max()
            if D > rad and m_@c/D < np.cos(min(np.pi,np.arccos(wide)+np.arcsin(rad/D))): continue
            nr = np.cross(q[1]-q[0],q[3]-q[0]) if t==0 else np.array([1.,0,0] if t==1 else [0,1.,0]); dn = d@nr; tt = (nr@(q[0]-e))/np.where(abs(dn)<1e-9,1e-9,dn); m = (tt>.01)&(tt<T); x = e[0]+d[...,0]*tt; y = e[1]+d[...,1]*tt
            if t == 0: m &= (x>=q[0,0]-1e-6)&(x<=q[1,0]+1e-6)&(y>=q[0,1]-1e-6)&(y<=q[3,1]+1e-6)
            else:
                g = (y-q[0,1])/(q[1,1]-q[0,1]) if t==1 else (x-q[0,0])/(q[1,0]-q[0,0]); z = e[2]+d[...,2]*tt; m &= (g>=-1e-6)&(g<=1+1e-6)&(z<=q[0,2]+(q[1,2]-q[0,2])*g+1e-6)&(z>=q[3,2]+(q[2,2]-q[3,2])*g-1e-6)
            T[m] = tt[m]; K[m] = t; I[m] = (i,j)
        for b,m_ in enumerate(mod.beetles(ph)): tt = mod.creature(e,d,m_); m = tt<T; T[m] = tt[m]; K[m] = 5+b
        return None,T,K,I,e+d*np.where(T<1e8,T,0)[...,None],d
def phase(k): return ((k-F)//2)%16
UNITS = DIVE*16+F-DIVE
if __name__ == '__main__':
    r = int(sys.argv[1]); k = sys.argv[2]; todo = [(a,p) for a in range(DIVE) for p in range(16)]+[(a,phase(a)) for a in range(DIVE,F)]
    if k == 'join': 
        o = np.zeros((UNITS,2048),np.uint8)
        for i in range(8): o[[n for n,t in enumerate(todo) if t[0]%8 == i]] = np.fromfile(f'build/r{r}_{i}',np.uint8).reshape(-1,2048); os.remove(f'build/r{r}_{i}')
        o.tofile(f'build/ride{r}.bin')
    elif k == 'sheet':
        from PIL import Image; s = Ride(r); K = [int(a) for a in sys.argv[4:]] or [0,5,9,12,15,18,21,26,33,40,46,51,55,58,61,64,67,70,74,78,82,87,92,103]; S = Image.new('RGB',(6*260,((len(K)+5)//6)*172))
        for n,a in enumerate(K): S.paste((s.A if a<DIVE+17 else s.B).pil(s.picture(a,(a//2 if a<DIVE else phase(a)))),(n%6*260,n//6*172))
        S.save(sys.argv[3])
    else:
        s = Ride(r); k = int(k); K = list(range(F)); mine = [t for t in todo if t[0]%8 == k]; f = {}
        for a,p in mine: c = s.picture(a,p); f[a,p] = (c[:,0::4]<<6|c[:,1::4]<<4|c[:,2::4]<<2|c[:,3::4]).astype(np.uint8).tobytes().ljust(2048,b'\0')
        open(f'build/r{r}_{k}','wb').write(b''.join(f[t] for t in mine))
