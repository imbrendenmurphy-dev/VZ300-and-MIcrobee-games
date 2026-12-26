"""Films the title: tools/chimes.py's events, seen.   py tools/titlefilm.py K  films share K (0-7), then join -> build/title.npy (pictures of 64 x 128); sheet OUT.png"""
import os, sys; os.environ['SECTION'] = '99'; sys.path[:0] = ['tools','.']
import numpy as np, course, chimes
from course import *
N = chimes.N; HOPS = chimes.hops(); LAND = [2.2,.5,.5,.5,4.5,2.5,2.5]
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
F = dict(zip(GL,"""75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def text(a,s,x,y,c=Y):
    for n,ch in enumerate(s):
        for r,d in enumerate(F[ch]):
            for k in range(3):
                if int(d)>>(2-k)&1: a[y+r,(x+n)*4+k] = c
def ball(a,x,y,r,spin=0,c=G):                                    # x, y = its middle, in dots and rows; r in dots
    yy,xx = np.mgrid[0:64,0:128]; u = (xx+.5-x)/r; v = (yy+.5-y)*1.5/r; d = np.hypot(u,v)
    a[d<1+1.3/r] = B; a[d<1] = c; a[np.hypot(u+.35,v+.4)<.42] = Y
    if c == G: a[(d<1)&(np.hypot(u-.6*np.cos(spin),v-.6*np.sin(spin))<.38)] = R
def heights_at(p):                                               # each letter: struck, it dips and swings back
    o = np.zeros(7)
    for q,l in HOPS:
        t = (p-q)/25
        if 0 <= t < 1.6: o[l] += -8*np.exp(-t/.22)*np.cos(t*17)
    return np.round((o+1.2*np.sin(p*.09+np.arange(7)*.9))*4)/4
def spot(l,h): X,Y_ = Cam(0).project((((1+6*l+LAND[l])*C),C+.8,20.+h)); return float(X),float(Y_)+11
def hopper(p):
    e = heights_at(p); q = [k for k in range(len(HOPS)) if HOPS[k][0] <= p]
    if not q: t = (HOPS[0][0]-p); x,y = spot(HOPS[0][1],0); return x,y-3.4-t*t*.5
    k = q[-1]; p0,a = HOPS[k]; x0,y0 = spot(a,e[a])
    if k+1 == len(HOPS):
        if p < chimes.FALL: t = p-p0; h = 3.; return x0+min(t*1.1,7),y0-3.4-max(0,h-(t-4)**2*h/16 if t < 8 else 0)
        t = p-chimes.FALL; return x0+7+t*1.7,y0-3.4+t*t*.11
    p1,b = HOPS[k+1]; x1,y1 = spot(b,e[b]); T = p1-p0; s = (p-p0)/T
    if T > 13:                                                   # a long wait: small bounces on the spot first
        w = T-10
        if p-p0 < w: s2 = ((p-p0)%7)/7; return x0,y0-3.4-4*4*s2*(1-s2)*max(0,1-(p-p0)/w)
        s = (p-p0-w)/10; T = 10
    return x0+(x1-x0)*s, y0+(y1-y0)*s-3.4-4*min(9,1.1*T)*s*(1-s)
def picture(p):
    h = course.h0.copy(); e = heights_at(p)
    for l in range(7): s = slice(1+6*l,7+6*l); h[s] = np.where(h[s]==VOID,VOID,h[s]+e[l])
    course.HT[0] = h; course.FACES[0] = None; a = np.full((64,128),B); a[11:64] = render(0,0,2)[:53]
    a[35:] = B
    text(a,'COURSE',1,36)                                        # its number and name, and the times: the program writes them
    if p//12%2 == 0: text(a,'PRESS FIRE',1,50)
    text(a,'S: SOUND OFF',1,58,G)
    for L in chimes.bounces():                                   # the small marble
        for k,q in enumerate(L):
            d = (L[k+1]-q) if k+1 < len(L) else 8
            if q <= p < q+d: s = (p-q)/d; ball(a,75-(p-L[0])*.5,59.5-4*s*(1-s)*d*1.5,2.6,p*.5,R)
        if L[0]-7 <= p < L[0]: ball(a,75,59.5-(L[0]-p)**2*.55,2.6,p*.5,R)
    for n,q in enumerate(chimes.extras('d')):                    # drops fall from the letters, and spread where they land
        x = (61,70,65,72,59)[n%5]; t = p-q
        if -6 <= t < 0: yy = int(61-t*t*.75); a[max(yy-2,0):yy+1,x:x+1] = G; a[yy-1:yy+1,x-1:x+2] = G
        if 0 <= t < 6: a[62,[x-2-t,x+2+t]] = G; a[61 if t < 3 else 62,[x-1-t//2,x+1+t//2]] = G
    for n,q in enumerate(chimes.extras('b')):                    # bubbles rise behind the words
        for k,o in enumerate((0,2,3.5,5.5,7,9)):
            t = p-q-o; x = (62,72,67,73,63,70)[k]+n%2; r = 1.9+.8*(k%3)
            if 0 <= t < 22:
                yy,xx = np.mgrid[0:64,0:128]; d = np.hypot(xx+.5-x-1.5*np.sin(t*.7+k),(yy+.5-(64-t*1.45))*1.5); m = (abs(d-r)<.75)&(yy>=34); a[m] = G
    x,y = hopper(p); ball(a,x,y,4.6,p*.45); return a.astype(np.uint8)
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'join': np.save('build/title.npy',np.concatenate([np.load(f'build/tf{i}.npy') for i in range(8)])); [os.remove(f'build/tf{i}.npy') for i in range(8)]
    elif k == 'sheet':
        from PIL import Image; S = Image.new('RGB',(4*260,4*196))
        for n,p in enumerate((2,24,36,75,100,112,180,186,200,276,384,410,500,530,550,566)): S.paste(pil(picture(p)),(n%4*260,n//4*196))
        S.save(sys.argv[2])
    else: k = int(k); np.save(f'build/tf{k}.npy',np.array([picture(p) for p in range(N*k//8,N*(k+1)//8)]))
