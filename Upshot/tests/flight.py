"""py tests/flight.py : does a ball in the open go as far as its speed says?  Every speed, both ways, up and across, over bare floor; and no step back."""
import sys; sys.path.insert(0,'tests')
from bots import *
if len(sys.argv)<2: P=[subprocess.Popen([sys.executable,sys.argv[0],str(t)]) for t in range(3)]; sys.exit(any([p.wait() for p in P]))
e=Emu(); bad=0
for t,(cx,cy) in [(int(sys.argv[1]),((9.1,12.5),(9.1,24),(9.1,23.3))[int(sys.argv[1])])]:
    start(e,t); e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke nocatch 250',*['poke %d 0'%(0x7D00+ids(t)[k]) for k in ids(t) if k[0] in 'ub'],'snap A')
    for ax in 'xy':
        for v in (-40,-34,-30,-27,-24,-15,-5,5,15,24,27,30,34,40):
            x,y=(cx-v*.06,cy) if ax=='x' else (cx,cy-v*.06); w=lambda n,u:['poke %s %d'%(n,int(u)&255),'poke %s+1 %d'%(n,int(u)>>8&255)]
            e.go('restore A','poke nocatch 250','poke saver 0',*w('px',x*256),*w('py',(y+2)*256),*w('camx',cx*256),*w('camy',(max(8,cy)+2)*256),*w('vx',v*655.36 if ax=='x' else 0),*w('vy',v*655.36 if ax=='y' else 0)); o=e.see(t); d=[]
            for i in range(3): p=o; o=e.see(t); m=(p['v'+ax]+o['v'+ax])/2*.04; d.append((o[ax]-p[ax])-m)
            if max(map(abs,d))>.15: bad+=1; print(NM[t],ax,v,'off by',' '.join('%.2f'%q for q in d))
print(NM[t],'flight:','as it should be' if not bad else '%d WRONG'%bad); sys.exit(bad>0)
