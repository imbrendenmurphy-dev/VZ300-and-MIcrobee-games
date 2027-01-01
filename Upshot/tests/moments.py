"""py tests/moments.py : the scenery moving, and every film that a caught ball starts, from the running game -> build/momshot.png"""
import sys; sys.path.insert(0,'tests'); from bots import *
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def one(t):
    e=Emu(); start(e,t); I=ids(t); w=lambda n,v:['poke %s %d'%(n,int(v)&255),'poke %s+1 %d'%(n,int(v)>>8&255)]; v=lambda u:u*655.36; ims=[]; T=[]
    e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke saver 250','poke nocatch 0','snap A')
    def put(x,y,vx,vy): return [*w('px',x*256),*w('py',(y+2)*256),*w('camx',min(14,max(5,x))*256),*w('camy',(max(7.5,y)+2)*256),*w('vx',v(vx)),*w('vy',v(vy))]
    def shot(): e.go('screen build/v/ms%d.png 1'%t); ims.append(Image.open('build/v/ms%d.png'%t).convert('RGB').copy())
    def film(setup,nm):
        e.go('restore A',*setup); n=0; k=0; L=[]
        for i in range(200):
            o=e.see(t); L.append(o)
            if o['filmn']: 
                if n in (4,20,34,46): shot()
                n+=1
            elif n: 
                k+=1
                if k in (1,6): shot()
                if k==6: break
        while len(ims)%6: ims.append(Image.new('RGB',(256,192)))
        T.append('%s: %d pictures, then ball %.1f,%.1f v %.0f,%.0f state %d, errors %s'%(nm,n,o['x'],o['y'],o['vx'],o['vy'],o['state'],e.go('peek errors 1')[-1]))
    e.go('restore A',*put(*((13,20,0,0),(11,21.5,0,0),(10,23,0,0))[t]))
    for i in range(24):
        e.go(*put(*((13,20,0,0),(11,21.5,0,0),(10,23,0,0))[t])); e.see(t)
        if i%4==3: shot()
    if t==0: film(['poke %d 0'%(0x7D00+I['door']),*put(8.1,20.5,0,6)],'shaft')
    if t==1: film(put(15.5,16.6,0,0),'crater'); film(['poke %d 2'%RS[1]['trips'],*put(15.5,16.6,0,0)],'third crater')
    if t==2: film(put(9.1,14.6,0,0),'whirlwind'); film([*['poke %d 0'%(0x7D00+I[k]) for k in ('b1','b2','b3')],*put(13.75,18.5,0,14)],'ice')
    return ims,T
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,range(3)))
L=[i for r in R for i in r[0]]; o=Image.new('RGB',(6*258,(len(L)+5)//6*194)); [o.paste(m,(k%6*258,k//6*194)) for k,m in enumerate(L)]; o.save('build/momshot.png')
for r in R: print('\n'.join(r[1]))
