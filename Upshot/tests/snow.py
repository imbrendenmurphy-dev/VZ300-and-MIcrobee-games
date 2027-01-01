"""py tests/snow.py : 60 demonstrations (VZ200 and VZ300 timing, all tables): does the copier, or anything else, ever touch the video RAM while it is being shown?"""
import subprocess,re
from concurrent.futures import ThreadPoolExecutor
E='../../VZonPC/vzemu.exe'; H=open('tests/head.txt').read()
def go(j):
    k,t,g=j; f='build/t/sn%d%d%d'%j; h=('machine vz200\n'+H+'fieldt 70650\n') if k else H
    open(f+'.txt','w').write(h+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes %d\npoke demo 1\nsnowreset\n'%(t+1,60+g*23)+'poke demot+1 0\nframes 500\n'*9+'snow\n'); o=subprocess.run([E,f+'.txt'],capture_output=True,text=True).stdout; return j,re.findall(r'^snow: (.*)',o,re.M)[-1],'CRASH' in o
with ThreadPoolExecutor(6) as ex: R=list(ex.map(go,[(k,t,g) for k in (0,1) for t in range(3) for g in range(10)]))
print('snow or crash:',[r for r in R if r[1][:2]!='0 ' or r[2]],'of',len(R),'games')
