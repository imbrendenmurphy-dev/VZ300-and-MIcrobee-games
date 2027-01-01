"""Recordings for publishing, in build/promo.   py tests/promo.py attract [FIELDS] | game SKILL TABLE SEED
attract: switching the machine on, then the show as it runs by itself.  game: a test player (tests/bots.py) at the real keys; the .json beside it says what happened at which field of the recording."""
import sys,os,json; sys.path.insert(0,'tests'); import bots
P='build/promo/'
def attract(n):
    s=open('tests/head.txt').read().replace('crash\n','').replace('sd release','sdspc 64\nsd build/promo/sd').replace('vz release/UPSHOT.VZ\n','')
    s+='rom auto\nquiet\nwav %srec.wav\nvideo %srec.vid border\nframes 200\n'%(P,P)+''.join('type %s\nframes 8\n'%c for c in 'LOAD"UPSHOT"')+'frames 25\ntype \\r\n'
    s+='until PLAYER 6000\n'+'frames 250\npeek filmn 1\n'*(n//250)+'videoend\nwavend\nsnow\nsdhits\npeek errors 1\n'; open(P+'rec.txt','w').write(s); os.system('..\\..\\VZonPC\\vzemu.exe %srec.txt > %srec.log'%(P,P)); print(open(P+'rec.log').read()[-900:])
def game(k,t,seed):
    nm='%s%d_%d'%(k,t,seed); log=[]; f0=[0]
    def start(e,t):
        e.go('until PLAYER 6000','frames 60','tap Z 8','frames 90','tap %d 8'%(t+1)); o=e.go('until draw_ball 50','quiet','video %s%s.vid'%(P,nm)); import re; f0[0]=int(re.search(r'frame (\d+)',' '.join(o))[1]); e.go('frames 500')
    see=bots.Emu.see
    def look(e,t):
        o=see(e,t); log.append(dict(n=o['f']-f0[0],**{q:o[q] for q in 'state x y vx vy pull mult filmn frz zoom score tilted balls'.split()},on=list(o['on'][:14]))); return o
    bots.Emu.see=look; bots.start=start; E=[]; q=bots.Emu.__init__
    def init(e): q(e); E.append(e)
    bots.Emu.__init__=init; bots.play(k,t,1,seed); E[0].go('frames 250','videoend'); json.dump(log,open(P+nm+'.json','w'))
if __name__=='__main__': attract(int((sys.argv[2:] or [9000])[0])) if sys.argv[1]=='attract' else game(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
