"""py tests/rules.py TABLE : each rule by itself, the ball put where it matters"""
import sys; sys.path.insert(0,'tests')
from bots import *
t=int(sys.argv[1]); e=Emu(); start(e,t); I=ids(t); w=lambda n,v:['poke %s %d'%(n,int(v)&255),'poke %s+1 %d'%(n,int(v)>>8&255)]; v=lambda u:u*655.36
e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke saver 0','poke nocatch 0','snap A')
def put(x,y,vx,vy): return [*w('px',x*256),*w('py',(y+2)*256),*w('camx',min(14,max(5,x))*256),*w('camy',(max(7.5,y)+2)*256),*w('vx',v(vx)),*w('vy',v(vy))]
def run(n,stop=None,shot=None):
    L=[]
    for i in range(n):
        o=e.see(t); L.append(o)
        if stop and stop(o): break
    if shot: e.go('screen build/v/%s.png 2'%shot)
    return L
on=lambda o,k:o['on'][I[k]]
def over():                                                 # a film (the shaft, a crater, the ice) is waited for
    while e.see(t)['filmn']: pass
if t==0:
    e.go('restore A',*['poke %d 1'%(0x7D00+I['post'])],*put(9.1,8,0,-1)); L=run(5,shot='post1'); L+=run(40,lambda o:not on(o,'post'),'post2'); a=len(L); L+=run(60)
    print('post: hit after %.1f s at y %.1f; then up to y %.1f; post now %d; balls %d; path'%(a*.04,L[a-1]['y'],max(o['y'] for o in L[a:a+30]),on(L[-1],'post'),L[-1]['balls']),' '.join('%.1f,%.1f'%(o['x'],o['y']) for o in L[a::5]))
    e.go('restore A',*['poke %d 0'%(0x7D00+I['post'])],*put(9.1,6,0,-1)); L=run(200,lambda o:o['balls']<3); L+=run(3); print('without it: balls',L[-1]['balls'],'state',L[-1]['state'],'post again',on(L[-1],'post'))
    e.go('restore A','poke saver 250',*['poke %d 0'%(0x7D00+I['post'])],*put(9.1,6,0,-1)); L=run(100,lambda o:o['x']>18); L+=run(3); print('saver: balls',L[-1]['balls'],'post again',on(L[-1],'post'))
    e.go('restore A','poke %d 0'%(0x7D00+I['door']),*put(8.1,20.5,0,6)); s0=e.see(t)['score']; L=run(200,lambda o:o['frz']); print('shaft: +',L[-1]['score']-s0,'cart',on(L[-1],'cart')); f=L[-1]['f']
    while L[-1]['frz'] and L[-1]['f']-f<2500: e.go(*put(7,9,0,0)); L=run(6)
    print('blasting lasted %.1f s'%((L[-1]['f']-f)/50)); e.go(*put(7,9,0,0)); L=run(4); print('after: door',on(L[-1],'door'),'shaft lamp',on(L[-1],'shaft'),'cart',on(L[-1],'cart'),'goal stage',stage(t,L[-1],I))
    e.go('restore A'); s=0
    for k,x in (('d1',13.1),('d2',14.9),('d3',16.7)): e.go(*put(x,13,0,20)); L=run(30,lambda o:not on(o,k)); print(k,'score',L[-1]['score'])
    print('door',on(run(2)[-1],'door'))
if t==1:
    for name,setup in (('bumped',[]),('from a flipper',['poke %d 75'%RS[1]['shot']])):
        e.go('restore A',*['poke %d 0'%(0x7D00+I[k]) for k in ('u1','u3')],'poke %d 1'%(0x7D00+I['u2']),'poke %d 1'%RS[1]['pos'],'poke %d 90'%RS[1]['wait']); s0=e.see(t)['score']; e.go(*put(9.1,23,0,12),*setup); L=run(40); print('saucer,',name,': +',max(o['score'] for o in L[:12])-s0,'hits',L[11]['hits'],'still there',on(L[2],'u2'))
    e.go('restore A','poke %d 2'%RS[1]['hits'],*['poke %d 0'%(0x7D00+I[k]) for k in ('u1','u3')],'poke %d 1'%(0x7D00+I['u2']),'poke %d 1'%RS[1]['pos'],'poke %d 90'%RS[1]['wait']); s0=e.see(t)['score']; e.go(*put(9.1,23,0,12),'poke %d 75'%RS[1]['shot']); L=run(12); print('the last: +',L[-1]['score']-s0,'door',on(L[-1],'door'))
    e.go('restore A')
    for k in range(4): k and over(); s0=e.see(t)['score']; e.go('poke nocatch 0','poke frz 0',*put(15.5,16.6,0,0)); L=run(60,lambda o:o['score']!=s0); L+=run(4); print('crater',k+1,'+',L[-1]['score']-s0,'zero gravity',L[-1]['frz']); e.go('screen build/v/crater%d.png 2'%k)
    for nm,x,y,key in (('lower left',7,8,'Z'),('lower right',11.2,8,'M'),('upper left',3.2,18.3,'Z'),('no flipper',7,8,None)):
        e.down=set(); e.go('restore A','poke px_f 0',*put(x,y,0,-3)); e.go(*(['poke %d 160'%RS[1]['wells']])); best=0; up=0
        for i in range(40):
            o=e.see(t); q=int(e.go('peek %d 1'%RS[1]['shot'])[-1].split(':')[1].strip(),16); e.go('poke %d 160'%RS[1]['wells']); best=max(best,q); up=max(up,o['vy'])
            e.keys({key} if key and i>3 and o['y']<(y-1.1 if y<10 else 17.35) else set())
        e.keys(set()); print('from the',nm,': thrown at %.0f, counts as a shot: %d'%(up,best))
if t==2:
    e.go('restore A'); s=0
    for i in range(4): e.go('poke frz 0',*put(4.75+3*i,18.5,0,14)); L=run(25,lambda o:not on(o,'b%d'%(i+1))); print('ice',i+1,L[-1]['score'])
    over(); e.go('poke frz 0','poke %d 0'%RS[2]['again'],*put(9.1,24,0,14)); s0=e.see(t)['score']; L=run(20,lambda o:o['hits']); print('tower +',L[-1]['score']-s0)
