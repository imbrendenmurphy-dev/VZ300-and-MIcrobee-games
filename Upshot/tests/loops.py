"""py tests/loops.py : can the ball get stuck or into a loop it never leaves?  Balls let go all over each table, nobody at the flippers, 40 seconds each: every one must drain or
come back to the plunger.  Prints those that do not."""
import re,subprocess,os,sys
sys.path.insert(0,'tools'); from table import *
E='../../VZonPC/vzemu.exe'; os.makedirs('build/t',exist_ok=True); H=open('tests/head.txt').read(); Q=[]
for t,T in enumerate(TABLES):
    tb=T(); L=[(x,y) for x in np.arange(1.2,17.5,2.3) for y in np.arange(9,34,3.1) if tb.solid(x,y)>.1 and ((x-10)/10)**2+(max(0,y-tb.DT)/(tb.H-tb.DT))**2<.8 and not any(abs(x-b[0])<1.7 and b[1]-.5<y<b[1]+4.6 for b in [((b[0]+b[1])/2,b[2]) for k,b in tb.BARS.items() if k=='door']) and not(t==0 and x>12 and 15<y<17.5)]
    for part in range(6):
        s=H+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes 100\npoke fresh 0\npoke filmn 0\npoke zoom 0\npoke state 1\nsnap A\n'%(t+1)
        for x,y in L[part::6]:
            w=lambda n,v:'poke %s %d\npoke %s+1 %d\n'%(n,int(v)&255,n,int(v)>>8&255)
            s+='restore A\nprint AT %.1f %.1f\n'%(x,y)+w('px',x*256)+w('py',(y+2)*256)+w('camy',min(30,max(8,y))*256+512)+w('vx',900)+w('vy',0)+'poke saver 0\n'+('poke frz 0\nframes 100\npeek balls 1\npeek state 1\npeekw px\npeekw py\n'*20)
        n='build/t/loop%d%d'%(t,part); open(n+'.txt','w').write(s); Q.append((T.NAME,n))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda q:subprocess.run([E,q[1]+'.txt'],stdout=open(q[1]+'.log','w'),stderr=subprocess.DEVNULL),Q))
cut=[n for _,n in Q if open(n+'.log').read().count('\nAT ')<open(n+'.txt').read().count('\nprint AT')]
if cut: print('NOT FINISHED:',cut)
tot=bad=0; T=[]
for a,n in Q:
    for b in open(n+'.log').read().split('\nAT ')[1:]:
        r=re.findall(r'balls \w+: (\w+)\nstate \w+: (\w+)\npx = (\d+)\npy = (\d+)',b); tot+=1; d=[i for i,(z,s,x,y) in enumerate(r) if z!='03' or s=='00']; T.append(d[0]*2+2 if d else 99)
        if not d: bad+=1; print(a,'from',b.split('\n')[0],'still there:',' '.join('%.1f,%.1f'%(int(x)/256,int(y)/256-2) for _,_,x,y in r[-6:]))
T.sort(); print('%d balls let go, %d never came down; half were down in %d s, nine in ten in %d s'%(tot,bad,T[len(T)//2],T[len(T)*9//10]))
