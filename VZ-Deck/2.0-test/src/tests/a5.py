from run import *
import sys
ts=[]
C='sdspc 64|sdpart 32768'
# play each kind of music from /MUSIC/, come back, check the place is kept; then recents
for m,names in (('vz300',['G H']),):
    pass
def mus(n,mach,down):
    t=T('mus_'+n,mach,C); t.key('SPACE SPACE RETURN',60)
    for _ in range(down): t.key('SPACE',8)
    t.do('frames 20').key('RETURN',260).shot('play').do('regs').key('RETURN',200).see('return','/MUSIC/',f'{down+1}/  8').key(', ,',50).see('recent','/MUSIC/').do('frames 90').do('sdcheck'); return t
K=[('mod','vz300',1),('mid','vz300',2),('psg','vz200',3),('pt3','vz200',4),('s3m','vz300',5),('vgm','vz200',6),('xm','vz300',7),('mid2','vz200',2)]
def game(n,mach,keys):
    t=T('run_'+n,mach,C); t.key('SPACE RETURN',60).key('F',14).key(keys,16).key('RETURN',30).key('RETURN',400).shot('run').do('regs').do('sdcheck'); return t
G=[('xib','vz300','X I B'),('arg','vz200','A R G O'),('ghost','vz300','G H')]
which=sys.argv[1]
if which=='m1': ts=[mus(*a) for a in K[:4]]
if which=='m2': ts=[mus(*a) for a in K[4:]]
if which=='g': ts=[game(*a) for a in G]
check(ts,4)
for t in ts:
    for l in open(f'{S}/w/{t.a[0]}/log.txt'):
        if l.startswith('frame ') : print(t.a[0],l.strip()[:90])
