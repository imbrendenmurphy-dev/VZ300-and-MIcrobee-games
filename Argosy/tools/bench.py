"""bench.py [scene..]: frame rate of fixed flight scenes; screenshots and profiles go to build/bench."""
import os,subprocess,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'build/bench'; out.mkdir(parents=True,exist_ok=True); os.chdir(out)
open('argosy.sym','w').write('\n'.join(f'{a} {n}' for n,a in re.findall(r'^([\w.]+): EQU 0x0000([0-9A-F]+)',(ROOT/'build/main.sym').read_text(),re.M)))
rel,sym='../../release','argosy.sym'; want=sys.argv[1:]
S={n:int(a,16) for a,n in (l.split() for l in open(sym))}
EMU=str(Path.home()/'Documents/VZonPC/vzemu.exe')
def w16(a,v): v&=65535; return [f'poke ${a:04x} {v&255}',f'poke ${a+1:04x} {v>>8}']
def ship(k,x,y,z,t,hp=200,flag=0):
    ob=S['objects']; b=ob+32*k; c=[]
    c.append(f'poke ${b:04x} {t}'); c.append(f'poke ${b+1:04x} {flag}')
    c+=w16(b+2,x)+w16(b+4,y)+w16(b+6,z)
    m=[0,-64,0,0,0,0, 0,0,0,64,0,0, 0,0,0,0,0,-64]
    hi=[-64,0,0, 0,64,0, 0,0,-64]
    for i,v in enumerate(hi): c+=w16(b+8+2*i,v*256)
    for i,v in enumerate([0,2,0,200,0,0]): c.append(f'poke ${b+26+i:04x} {v}')
    return c
P=lambda n,v:[f'poke ${S[n]:04x} {v}']
scenes={
 'open':[],
 'turning':['down M','down S'],
 'fight':ship(1,-30,10,700,3)+ship(2,40,-20,900,2)+ship(3,0,30,1300,4)+w16(S['objects']+6,-6000),
 'planet':w16(S['planet'],1500)+w16(S['planet']+2,-1200)+w16(S['planet']+4,8000)+ship(1,-190,40,400,3)+ship(2,-40,160,800,2)+ship(3,200,-60,1100,5)+P('speed',0),
 'station':w16(S['objects']+6,420)+P('speed',0),
 'station2':w16(S['objects']+6,230)+P('speed',0),
}
scenes['dogfight']=scenes['fight']+['down M','down S']
def run(name):
    c=[f'sd {rel}',f'vz {rel}/ARGOSY.VZ',f"until ${S['title_screen.loop']:04x} 1200",'frames 40','tap SPACE 12',
       f"until ${S['docked_screen.keys']:04x} 1200",'frames 30','tap 1 12',f"until ${S['flight_in.loop']:04x} 1500",'frames 60',
       f"until ${S['flight_in.loop']:04x} 30"]
    c+=scenes[name]+P('spawn_t',255)+['snowreset','frames 8',f"until ${S['flight_in.loop']:04x} 30",
       f"tmark ${S['frame']:04x}",'prof 1','frames 120','tstats',f'screen b_{rel.split("/")[-1]}_{name}.png 1','profsave prof_%s.txt'%name,'snow']
    open('b.txt','w').write('\n'.join([f'sym {sym}']+c))
    o=subprocess.run([EMU,'b.txt'],capture_output=True,text=True); o=o.stdout+o.stderr
    if name in want or not want:
        f=re.search(r'fields per frame: (.*)',o).group(1); sn=re.findall(r'snow: (\d+)',o)
        ps=[(int(a),float(b)) for a,b in re.findall(r'(\d+):([\d.]+)%',f)]; av=sum(a*b for a,b in ps)/sum(b for a,b in ps)
        print(f'{name:9s} {50/av:5.1f} fps  avg {av:4.2f} fields [{f.strip()}] snow {sn[-1]}')
for n in (want or scenes): run(n)
