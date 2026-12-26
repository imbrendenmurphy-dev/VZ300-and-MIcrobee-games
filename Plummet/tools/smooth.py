"""How far do things move on the screen from one rail picture to the next?"""
import sys; sys.path.insert(0,'tools')
from course import *
pts = np.array([(i*C,j*C,h0[i,j]) for i in range(NX) for j in range(NY) if h0[i,j]>VOID]); a = []
for n in range(NCAM-1):
    x,y = Cam(n).project(pts); u,v = Cam(n+1).project(pts); m = (x>0)&(x<128)&(y>0)&(y<56); a += list(zip(abs(u-x)[m],abs(v-y)[m]))
a = np.array(a); print(NCAM,'rail pictures; per step: median',np.median(a,0).round(2),'95%',np.percentile(a,95,0).round(2),'worst',a.max(0).round(2),'(dots, rows)')
