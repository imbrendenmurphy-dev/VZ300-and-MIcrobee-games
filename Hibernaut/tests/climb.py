"""Fall into each slag pool that used to be a trap, and climb out, in the real game.   py tests/climb.py good|average|beginner LIFE [NAME]"""
import sys; sys.path[:0]=['tests','tools']
from players import *
P=[(4,99,90,(84,92,54),'choir A'),(4,143,90,(150,158,70),'choir B'),(4,166,90,(150,158,70),'choir C'),(3,112,38,(92,100,30),'foundry L'),(3,125,38,(92,100,30),'foundry M'),(3,146,38,(92,100,30),'foundry R'),(6,101,60,(84,94,46),'hull A'),(6,146,60,(132,140,46),'hull B'),(6,191,60,(174,184,44),'hull C')]
lv=sys.argv[1]; life=int(sys.argv[2]); P=[p for p in P if p[3+1].startswith(sys.argv[3] if len(sys.argv) > 3 else '')]
for r,x,y,(a,b,f),nm in P:
  for n in range(2):
    pw=0b1111111 | (0 if r in(3,4) else 1<<7)
    s=Player(lv,lv[0]+'climb%s%d'%(nm.replace(' ',''),n),30); s.file='build/t/climb_%s'%lv; s.begin((r,x,y),0 if r==6 else 1<<r,pw,(),(3,4),(),life); s.poke(restr=0, hlife=life)
    for w in (0,1): s.mask(r,w)[:]=True
    d=s.on(); t=s.pics
    try:
        for k in range(3000):
            d=s.on()
            if not s.inslag(d) and d['hmode']==0 and d['hy']<=(y-4)*4: break
            d=s.out(d) if s.inslag(d) else (s.pic(0) or s.on())
            if s.died: break
        e='died' if s.died else 'off the slag after %.1f s, life %d of %d'%((s.pics-t)/25,s.on()['hlife'],life)
        if not s.died:
            s.to(a*4,b*4,f*4-1,f*4+2,1,'the bank'); e+='; on the bank after %.1f s, life %d'%((s.pics-t)/25,s.on()['hlife'])
    except Exception as q: e='%s: %s %s (life %s, died %s)'%(nm,type(q).__name__,q,s.last and s.last['hlife'],s.died)
    print(lv,nm,e,flush=True)
    if n==0 and lv=='good': s('screen build/t/climb_%s.png'%nm.replace(' ','_'))
    s.p.kill(); s.pilot.p.kill()
