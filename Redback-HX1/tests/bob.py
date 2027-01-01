# py tests/bob.py : how much the helicopter goes up and down over the city (56 s of the Rooftops flight on autopilot)
import subprocess,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); t=subprocess.run(['../VZonPC/vzemu.exe','tests/bob.txt'],capture_output=True,env=dict(os.environ,RANDRAM='3')).stdout.decode('latin1')
a=[int(x,16) for x in re.findall(r'^alt \w+: (\w+)',t,re.M)]; d=[q-p for p,q in zip(a,a[1:])]; s=[x>0 for x in d if x]
print(len(a),'samples; rows climbed',sum(x for x in d if x>0),'; sunk',-sum(x for x in d if x<0),'; changes of direction',sum(p!=q for p,q in zip(s,s[1:])),'; fastest fall',-min(d)*12.5,'rows a second; mean height %.1f'%(sum(a)/len(a)))
