"""py tests/aim.py TABLE SIDE [REPS] : a ball held on a flipper (0 left, 1 right), let roll, struck at many places, at different moments: where does it cross 24.5, does it reach the pad, what does it do first?"""
import sys; sys.path.insert(0,'tests')
from bots import *
t,side=int(sys.argv[1]),int(sys.argv[2]); reps=int(sys.argv[3]) if len(sys.argv)>3 else 3; e=Emu(); start(e,t); I=ids(t); w=lambda n,v:['poke %s %d'%(n,int(v)&255),'poke %s+1 %d'%(n,int(v)>>8&255)]; x=7 if side==0 else 2*CX-7
e.keys({'ZM'[side]}); e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke nocatch 250',*w('px',x*256),*w('py',9*256),*w('vx',0),*w('vy',0),'poke saver 250','frames 160'); e.see(t); e.go('snap H')
for q in range(0,20):
    want=.55+q*.1; out=[]
    for rep in range(reps):
        e.q=['restore H']; e.down={'ZM'[side]}; p=Player(t,dict(SKILL['expert'],see=0,err=0,miss=0),random.Random(1)); p.mode[side]=dict(err=0,miss=False,both=False,catch=False,roll=True,t=0,want=want); pr=None; c=None; top=0
        if t==1: e.go('poke %d %d'%(RS[1]['wells'],rep*75),'poke %d 0'%RS[1]['hits'])
        for i in range(70):
            o=e.see(t); K=p.act(o,0); e.keys(K if p.stats['flip'] else set()|(K&{'Q'}))
            if p.stats['flip']:
                top=max(top,o['y'])
                if pr and pr['y']<24.5<=o['y'] and c is None: c=pr['x']+(o['x']-pr['x'])*(24.5-pr['y'])/(o['y']-pr['y'])
                if o['y']<5 or o['state']!=1: break
                if c is not None and o['vy']<0: break
            pr=o
        out.append('%5s/%2.0f%s'%('%.1f'%c if c else '-',top,'*' if o['state']==4 else ''))
    print('LR'[side],'%.2f'%want,' '.join(out),flush=True)
