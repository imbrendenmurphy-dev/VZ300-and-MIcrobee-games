"""py tests/jackpot.py : the line below the picture when a jackpot's film runs: score and words whole?  All tables, VZ300 and VZ200; snow, errors -> build/jackline.png"""
import subprocess,re; from PIL import Image
H=open('tests/head.txt').read(); E='../../VZonPC/vzemu.exe'; S={l.split()[1]:int(l.split()[0],16) for l in open('build/main.sym') if len(l.split())==2}; m=S['s_jackpot']; P=[]
for z in (0,1):
    for t in range(3):
        n='jk%d%d'%(z,t); L=['until PLAYER 9000','frames 60','tap Z 8','frames 90','tap %d 8'%(t+1),'frames 400','down SPACE','frames 30','up SPACE','frames 90','snowreset']
        L+=['until T_GOAL 40' if 'T_GOAL' in S and 0 else 'frames 3']+['poke digits+%d %d'%(i,v) for i,v in enumerate((1,9,2,6,1,0))]+['poke msg %d'%(m&255),'poke msg+1 %d'%(m>>8),'poke msgt 120','poke jackp 1']
        for k,f in enumerate((12,60,130)): L+=['frames %d'%f,'screen build/v/%s%d.png 1'%(n,k)]
        L+=['frames 250','screen build/v/%s3.png 1'%n,'snow','sdhits','peek errors 1','peek mult 1','peek sndon 1']
        open('build/t/%s.txt'%n,'w').write(('machine vz200\nfieldt 70650\n' if z else '')+H+'\n'.join(L)+'\n'); P.append((n,subprocess.Popen([E,'build/t/%s.txt'%n],stdout=subprocess.PIPE,text=True)))
o=Image.new('RGB',(4*258,6*194))
for r,(n,p) in enumerate(P):
    print(n,[l for l in p.communicate()[0].split('\n') if re.match('snow|commands|errors|mult|sndon|.*CRASH|.*rror',l)])
    for k in range(4): o.paste(Image.open('build/v/%s%d.png'%(n,k)).convert('RGB'),(k*258,r*194))
o.save('build/jackline.png')
