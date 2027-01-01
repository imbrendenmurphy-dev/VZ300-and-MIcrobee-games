"""py tests/games.py [fields] : the computer plays two games on each table from the plunger, at different moments.  Late pictures, is the ball in the picture, what happened, points."""
import re,subprocess,sys,os,collections
N=int(sys.argv[1]) if len(sys.argv)>1 else 6000; E='../../VZonPC/vzemu.exe'; os.makedirs('build/t',exist_ok=True); H=open('tests/head.txt').read(); Q=['nfields','state','zoom','filmn','dotx','doty','balls','frz','mult','demo','loaded']; NM=('MINE','MARS','BLIZ'); J=[(t,g) for t in range(3) for g in range(2)]
for t,g in J: open('build/t/game%d%d.txt'%(t,g),'w').write(H+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes %d\npoke demo 1\n'%(t+1,60+g*17)+('poke demot+1 0\nframes 2\n'+''.join('peek %s 1\n'%q for q in Q)+'peekw px\npeekw py\npeek ONOFF 12\npeek digits 6\n')*(N//2)+'snow\npeek errors 1\npeek escapes 1\nstack $7E00 $7FF0\n')
P=[subprocess.Popen([E,'build/t/game%d%d.txt'%j],stdout=open('build/t/game%d%d.log'%j,'w')) for j in J]; [p.wait() for p in P]
for t in range(3):
    late=tot=off=pl=0
    for g in range(2):
        s=open('build/t/game%d%d.log'%(t,g)).read(); L=re.findall(''.join(r'%s \w+: (\w+)\n'%q for q in Q)+r'px = (\d+)\npy = (\d+)\nONOFF \w+: ([0-9A-F ]+)\ndigits \w+: ([0-9A-F ]+)\n',s,re.I); q=[[int(x,16) for x in l[:11]]+[int(l[11]),int(l[12]),l[13].split(),''.join(x[1] for x in l[14].split())] for l in L]; ev=[]; best='0'; lost=0; time=0
        q=[r for r in q if r[10]==t]
        for a,b in zip(q,q[1:]):
            if a[1]!=b[1] and b[1]>1: ev.append(('ride','over','cup','magnet')[b[1]-2])
            if a[3]==0<b[3]: ev.append('FILM%d'%b[3])
            if a[7]==0<b[7]: ev.append('X3')
            if b[8]>a[8]: ev.append('NEWTABLE')
            if b[6]<a[6]: lost+=1; ev.append('lost@%d'%(q.index(b)/25))
            for i,(x,y) in enumerate(zip(a[13],b[13])):
                if x=='01' and y=='00' and i<5: ev.append('bar%d'%i)
        for r in q:
            if r[1]==1 and r[3]==0:
                tot+=1; late+=r[0]>2
                if r[2]==0: pl+=1; off+=not(r[4]<128 and r[5]<56)
        c=collections.Counter(e for e in ev if e[:4]!='lost'); print(NM[t],g,'exit',P[t*2+g].returncode,'%ds'%(len(q)/25),'score',max((r[14] for r in q),default=0),dict(c),[e for e in ev if e[:4]=='lost'],re.findall(r'^(?:errors.*|escapes.*|snow: \d+|.*CRASH.*)',s,re.M))
    print('   late %.1f%% of %d in play, ball outside the picture %.1f%%'%(100*late/max(1,tot),tot,100*off/max(1,pl)))
