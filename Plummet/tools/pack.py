"""Render the course into the card format.   bash tools/render.sh does it all.  SECTION=n py tools/pack.py K renders share K (0-7) of a section; then join
   Pictures are 2048 bytes: 56 rows x 32 bytes, then room for the camera's numbers.  Where no moving part is in view one picture serves all 16 phases."""
import sys; sys.path.insert(0,'tools')
from course import *
MOV = np.array([(i*C+a*C,j*C+b*C,z) for i,j in zip(*np.where((np.isin(kind,MOVING)|(mat==WATER)|(mat==GOO)|(mat==BOING)|BELT)&(h0>VOID))) for a in (0,1) for b in (0,1) for z in (h0[i,j]-(4.2 if kind[i,j]==3 else 10. if mat[i,j] in (WATER,GOO) else 1.),h0[i,j]+(4.5 if kind[i,j] in MOVING else 0))]+[(x*C+a,y*C+b,z+c) for bb in BEETLES if len(bb)==3 for f,t,z in [bb] for x,y in (f,t) for a in (-3,3) for b in (-3,3) for c in (0,2)]+[(f[0]*C+a,f[1]*C+b,z+c) for bb in BEETLES if len(bb)>3 for f,r,z in [bb[:3]] for a in (-r-2,r+2) for b in (-r-2,r+2) for c in (0,3.4)]+[(0.,0.,0.)]*TITLE).reshape(-1,3)
def moving(n):
    if TITLE: return True
    if not len(MOV): return False
    x,y = Cam(n).project(MOV); return x.max()>=0 and x.min()<128 and y.max()>=0 and y.min()<56
INDEX = []; _u = 0
NCAM = 1 if TITLE else NCAM
for _n in range(NCAM): _m = moving(_n); INDEX.append((_u,_m)); _u += PHASES if _m else 1
UNITS = _u
def picture(n, ph): u,m = INDEX[n]; return u+(ph if m else 0)
def bits(c): return (c[:,0::4]<<6|c[:,1::4]<<4|c[:,2::4]<<2|c[:,3::4]).astype(np.uint8).tobytes().ljust(2048,b'\0')
if __name__ == '__main__':
    if sys.argv[1] == 'join':
        d = b''.join(open(f'build/q{SEC}_{k}','rb').read() for k in range(8)); assert len(d) == UNITS*2048; open(f'build/pictures{SEC}.bin','wb').write(d); print('section',SEC,':',NCAM,'camera places,',sum(m for _,m in INDEX),'with moving parts:',UNITS,'pictures')
    else:
        todo = [(n,p) for n in range(NCAM) for p in range(PHASES if INDEX[n][1] else 1)]; k = int(sys.argv[1]); f = open(f'build/q{SEC}_{k}','wb')
        for n,p in todo[UNITS*k//8:UNITS*(k+1)//8]: f.write(bits(render(n,p,2)))
