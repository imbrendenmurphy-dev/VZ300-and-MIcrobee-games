"""py tests/flysum.py N ..  : flies those missions with the autopilot, side by side; a line each"""
import subprocess,sys,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); ks=sys.argv[1:] or [str(k) for k in range(11)]
P={k:subprocess.Popen(['../VZonPC/vzemu.exe','tests/fly%s.txt'%k],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,RANDRAM='3')) for k in ks}
for k,p in P.items():
    t=p.communicate()[0].decode('latin1'); open('build/t/fly%s.log'%k,'w').write(t); g=lambda r,d='?': (re.findall(r,t) or [d])[-1]
    a=g(r'until new_game: reached at frame (\d+)','0'); b=g(r'until done: reached at frame (\d+)','')
    print(k,'DONE in %d s'%((int(b)-int(a))/50) if b else 'NOT DONE',*('%s %d'%(n,int(g(n+r' \w+: (\w+)','0'),16)) for n in ('todo','lives','fuel','armour','wayn','errors')),'at',g(r'px = (\d+)'),g(r'py = (\d+)'),'late',g(r'fields per frame:(.*?)\('),'work',g(r'(p50.*?)p75'),g(r'(p99:\d+%)'),'snow',g(r'snow: (\d+)'),g('ignored.*',''),g('CRASH.*',''))
