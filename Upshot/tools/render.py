"""py tools/render.py : every picture of every table -> build/KEY.bin, 2K each: 56 rows x 32 bytes, room for the camera, then what comes and goes (Rast.cs).  Skips a table that has not changed."""
import sys,os,subprocess,zlib,pickle,inspect,numpy as np
sys.path.insert(0,'tools'); import table; from table import *
def raster():
    if not os.path.exists('build/Rast.exe') or os.path.getmtime('build/Rast.exe')<os.path.getmtime('tools/Rast.cs'): subprocess.check_call(['C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/o+','/platform:x64','/out:build\\Rast.exe','tools\\Rast.cs'])
def write(t,sel=None,out=None):
    raster(); q,objs,at=t.maps(); pos=t.poses(at); b='build/'+t.KEY+('' if sel is None else '_look')
    with open(b+'.maps','wb') as f:
        i4=lambda *v:f.write(np.array(v,np.int32).tobytes()); i4(len(q),MH,len(MN),M['LINE'],at['phase'])
        for n in MN: a=t.mats[n]; i4(M[SIDE.get(n,n)],a[0],a[1] if len(a)>1 else 0,a[2] if len(a)>1 else 0)
        i4(t.mats['WALL'][0],t.mats['WSIDE'][0],len(t.RAILS))
        for k,r in enumerate(t.RAILS):
            p=railpath(r,.12).astype(np.float32); lo=hi=-1
            if k in t.LOOPS: z=np.where(p[:,2]>.55)[0]; mid=int(p[:,2].argmax()); lo,hi=mid-45,mid+45
            i4(lo,hi,len(p)); f.write(p.tobytes())
        i4(len(objs))
        for i,o,m,box in objs: i4(i,*o); i4(*m); f.write(np.array(box,np.float32).tobytes())
        for h,m in q: f.write(h.tobytes()); f.write(m.tobytes())
        bd,gr=t.far(); f.write(np.float32(t.H+.8).tobytes())
        f.write(bd.tobytes()); f.write(gr.tobytes())
    p=pos[0] if sel is None else [pos[0][i] for i in sel(t,pos)]; np.array([(c,)+tuple(v)+(u,) for c,v,u in p],np.float32).tofile(b+'.poses'); r=subprocess.run([os.path.abspath('build/Rast.exe'),b+'.maps',b+'.poses',b+'.bin'],check=True,capture_output=True,text=True); named(t,b+'.bin',4 if sel is None else 1,pos[1]); print(t.NAME+':',r.stdout.strip(),flush=True); os.remove(b+'.maps'); os.remove(b+'.poses'); return pos
def named(t,f,n,to):
    import ways,moments
    if n==4: ways.alive(t,f,min(to[k] for k,_ in moments.FILMS[t.KEY]))
    with open(f,'r+b') as h:
        for k in range(n):
            h.seek(k*2048); b=np.frombuffer(h.read(1792),np.uint8).reshape(56,32); a=np.zeros((56,128),np.uint8)
            for i in range(4): a[:,i::4]=b>>(6-2*i)&3
            t.stamp(a); h.seek(k*2048); h.write((a[:,0::4]<<6|a[:,1::4]<<4|a[:,2::4]<<2|a[:,3::4]).astype(np.uint8).tobytes())
def one(t):
    s=open('tools/table.py').read(); common=s[:s.index('# ====')]; key=str(zlib.crc32((common+inspect.getsource(type(t))+open('tools/Rast.cs').read()+open('tools/ways.py').read()+open('tools/fxdots.py').read()+open('tools/moments.py').read()+open('tools/lettering.py').read()).encode())); k='build/%s.key'%t.KEY
    if os.path.exists(k) and open(k).read()==key: return pickle.load(open('build/%s.pkl'%t.KEY,'rb'))
    pos=write(t); pickle.dump(pos,open('build/%s.pkl'%t.KEY,'wb')); open(k,'w').write(key); return pos
if __name__=='__main__': [one(T()) for T in TABLES]
