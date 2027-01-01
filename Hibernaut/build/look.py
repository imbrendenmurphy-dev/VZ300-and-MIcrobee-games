import subprocess,sys,numpy as np,os
from PIL import Image
P=np.array([[(48,210,0),(193,229,0),(76,58,180),(154,50,54)],[(191,200,173),(65,175,113),(200,78,240),(212,127,0)]],np.uint8)
T='build/look%d.bin'%os.getpid()
def rend(s,f,c,n): subprocess.check_call([os.path.abspath('build/film.exe'),s,str(f),str(c),str(n),T]); a=np.fromfile(T,np.uint8).reshape(c,8256); return a[:,:8192].reshape(c,64,128),a[:,8192:]
def rgb(a,c): return P[c[:,None].repeat(128,1),a]
if __name__=='__main__':
    ims=[]
    for q in sys.argv[2:]:
        s,n,*fs=q.split(','); row=[]
        for f in fs: a,c=rend(s,int(f),1,int(n)); row.append(rgb(a[0],c[0]))
        ims.append(np.hstack([np.pad(r,((1,1),(1,1),(0,0))) for r in row]))
    w=max(i.shape[1] for i in ims); im=np.vstack([np.pad(i,((0,0),(0,w-i.shape[1]),(0,0))) for i in ims]); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*3),0).save(sys.argv[1])
