"""The course table the VZ would hold: which rail picture belongs to each spot, and how high the scenery in front hides things there (the 'hide height')."""
import sys; sys.path.insert(0,'tools')
from course import *
def nominal(x, y): return ((np.asarray(x)[...,None]-RAIL[:,0])**2+(np.asarray(y)[...,None]-RAIL[:,1])**2).argmin(-1)
def hide(x, y, ph):                      # anything lower than this at (x, y) can't be seen from the spot's own camera
    n = nominal(x,y); az = np.radians(LOOK[n,2]); e = np.radians(ELEV)
    ex = LOOK[n,0]+DIST*np.cos(e)*np.cos(az); ey = LOOK[n,1]+DIST*np.cos(e)*np.sin(az); ez = LOOK[n,3]+DIST*np.sin(e); L = np.hypot(ex-x,ey-y); best = np.full(np.shape(x),-50.)
    for s in np.arange(.7,24,.15):
        t = s/L; best = np.maximum(best, (ground(x+(ex-x)*t, y+(ey-y)*t, ph)-ez*t)/(1-t))
    return best
def past(x, y, ph):                      # the same, but a floor that ends just there, towards the camera, hides nothing: what is lower than it is falling past it, in front
    b = hide(x,y,ph); g = ground(x,y,ph); az = np.radians(LOOK[nominal(x,y),2]); todo = g > VOID
    for t in (.4,.8,1.2,1.6,2.):
        x1 = x+np.cos(az)*t; y1 = y+np.sin(az)*t; m = todo&(ground(x1,y1,ph) < g-1.); b = np.where(m,np.minimum(b,hide(x1+.2*np.cos(az),y1+.2*np.sin(az),ph)),b); todo &= ~m
    return b
class Table:
    def __init__(s, res=1.):
        s.res = res; g = np.meshgrid((np.arange(int(NX*C/res))+.5)*res, (np.arange(int(NY*C/res))+.5)*res, indexing='ij'); s.cam = nominal(*g)
        s.hide = np.array([np.clip(np.round(past(*g,p)*4)/4,0,None) for p in range(PHASES)]); s.moving = (s.hide!=s.hide[0]).any(0)
        s.bytes = 2*NX*NY+2*s.cam.size+int(s.moving.sum())*PHASES
    def at(s, x, y): return np.clip(np.floor(np.asarray(x)/s.res).astype(int),0,s.cam.shape[0]-1), np.clip(np.floor(np.asarray(y)/s.res).astype(int),0,s.cam.shape[1]-1)
def ball_mask(tab, cam, p, ph, ruled=True):
    """p = centre of the marble.  Dots to draw: a disc, cut off in each column at the hide height."""
    bx, by = cam.project(p); k = cam.s*DIST/((p-cam.e)@cam.f); yy, xx = np.mgrid[0:H,0:W]; dx = (xx+.5-bx)*2/k; up = (by-yy-.5)*3/k; m = dx*dx+up*up < 1.05
    if ruled:
        i,j = tab.at(p[0]+cam.r[0]*dx[0], p[1]+cam.r[1]*dx[0]); hh = tab.hide[ph][i,j]; m &= p[2]+up/np.cos(np.radians(ELEV)) >= hh[None,:]
    return m
if __name__ == '__main__':
    res = float(sys.argv[1]); tab = Table(res); r = np.random.default_rng(3); st = {'rule':[], 'no rule':[]}; inside = {'rule':0,'no rule':0}; seen = []; n = 0
    while n < 150:
        x, y = r.uniform(0,NX*C), r.uniform(0,NY*C); ph = int(r.integers(16)); g = ground(x,y,ph)
        if g == VOID: continue
        ring = np.array([ground(x+np.cos(a),y+np.sin(a),ph) for a in np.arange(0,6.3,.4)])
        if ring.max() > g+.7: continue                      # not inside a wall
        h = hide(np.array([x]),np.array([y]),ph)[0]
        if h < g+.05 and r.random() < .9: continue          # mostly places where something is in front
        c = int(np.clip(nominal(np.array([x]),np.array([y]))[0]+r.integers(-8,9),0,NCAM-1)); p = np.array([x,y,g+1.]); ss = 3; cam,T,K,I,P,d = trace(c,ph,ss)
        oc = cam.e-p; b = d@oc; dd = (d*d).sum(-1); q = b*b-dd*(oc@oc-1); tt = np.where(q>0,(-b-np.sqrt(np.maximum(q,0)))/dd,1e9); truth = (tt<T).reshape(H,ss,W,ss).sum((1,3))
        n += 1; seen.append((truth>4).sum())
        for name,f in (('rule',True),('no rule',False)):
            m = ball_mask(tab,cam,p,ph,f); st[name].append((m!=(truth>4)).sum()); inside[name] += (m&(truth==0)).sum()+(~m&(truth==9)).sum()
    print('table cells of', res, 'radii:', tab.bytes, 'bytes;', {k:(f'mean {np.mean(v):.2f} wrong dots', f'worst {max(v)}', f'plainly wrong {inside[k]/n:.2f}') for k,v in st.items()}, 'dots of marble showing: mean', round(np.mean(seen),1))
