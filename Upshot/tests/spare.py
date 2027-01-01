"""py tests/spare.py : how much time each picture has left before it must be shown (T states; under 0: it came a field late by that much), in demonstrations of each table"""
import re,subprocess,sys,os
E='../../VZonPC/vzemu.exe'; H=open('tests/head.txt').read(); J=[(t,g) for t in range(3) for g in range(2)]
for t,g in J: open('build/t/sp%d%d.txt'%(t,g),'w').write(H+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes %d\npoke demo 1\n'%(t+1,60+g*17)+'poke demot+1 0\nframes 2\npeek nfields 1\npeekw idle\npeek state 1\npeek filmn 1\npeek loaded 1\npeek zoom 1\npeek how 1\npeekw vx\npeekw vy\n'*1500)
P=[subprocess.Popen([E,'build/t/sp%d%d.txt'%j],stdout=open('build/t/sp%d%d.log'%j,'w')) for j in J]; [p.wait() for p in P]
for t in range(3):
    D=[]; W=[]
    for g in range(2):
        for n,i,s,f,l,z,h,vx,vy in re.findall(r'nfields \w+: (\w+)\nidle = (\d+)\nstate \w+: (\w+)\nfilmn \w+: (\w+)\nloaded \w+: (\w+)\nzoom \w+: (\w+)\nhow \w+: (\w+)\nvx = (-?\d+)\nvy = (-?\d+)',open('build/t/sp%d%d.log'%(t,g)).read()):
            if int(l,16)==t and s=='01' and f=='00': W.append((h,max(abs((int(v)+32768)%65536-32768) for v in (vx,vy))//256)); D.append(int(i)*136-(int(n,16)-2)*70680)
    for nm,f in (('behind',lambda w:w[0]=='01'),('in front',lambda w:w[0]!='01'),('slow ball',lambda w:w[1]<57),('fast ball',lambda w:w[1]>=57)):
        q=[d for d,w in zip(D,W) if f(w)]; print('   %-10s %d, late %.1f%%'%(nm,len(q),100*sum(d<0 for d in q)/max(1,len(q))))
    D.sort(); n=len(D); print(('MINE','MARS','BLIZ')[t],n,'late %.1f%%'%(100*sum(d<0 for d in D)/n),' '.join('%g%%:%d'%(q,D[int(n*q/100)]) for q in (0,.5,1,2,3,5,10,15,25,50,75)))
