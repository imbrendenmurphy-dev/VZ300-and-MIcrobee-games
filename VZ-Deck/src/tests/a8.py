from run import *
ts=[]
for m in('vz300','vz200'):
    for n,d in(('mod',1),('pt3',4)):
        t=T(f'aft_{m}_{n}',m,'sdspc 64|sdpart 32768'); t.key('SPACE',20).key('R',200).key('X',70).key('SPACE RETURN',60)
        for _ in range(d): t.key('SPACE',10)
        t.do('frames 20').key('RETURN',300).shot('play').do('tap RETURN 12').do('frames 220').see('return','/MUSIC/',f'{d+1}/  8').do('sdcheck'); ts.append(t)
check(ts,4)
