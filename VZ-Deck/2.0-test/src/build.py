"""Builds VZ-DECK 2.0:  py build.py   -> out/SHELL.VZ, PLAYMID.VZ, PLAYMOD.VZ, DECK.CFG"""
import json,os,sys
from asm import assemble
CPU=3546900.0; TLOOP=188
def rd(f): return open(f,encoding='latin-1').read().replace('\r','')
def hdr(name,a): return b'  \0\0'+name.encode().ljust(17,b'\0')+b'\xf1'+bytes([a&255,a>>8])
# ---------------------------------------------------------------- the MIDI / MOD player
PB=[('count',1),('cur',1),('top',1),('lastkey',1),('rpt',1),('lz',1),('numv',3),('restore',1),('joyon',1),
 ('fsize',2),('pname',11),('secs',1),('ppq',2),('ntrk',1),('fend',2),('trk',128),('cend',2),('ntab',30),('vce',24),('pha0',2),('pha1',2),('pha2',2),('mind',2),('seqnow',1),('dreq',1),('evn',1),('stopf',1),('armed',1),('wfrac',1),('fcnt',1),('dshow',1),('gottitle',1),('lastpc',1),('nchg',1),('fl',2),('tempo',3),('newmin',2),('anyon',1),('tbase',2),('cstat',1),('mtype',1),('loseq',1),('hiseq',1),('mipit',1),('miseq',1),('sv_p',1),('sv_s',1),('sv_v',1),('t_semi',1),('t_oct',1),('pr0',4),('wt0',2),('wt2',1),('spsave',2),('nseed',2),('mc0',4),('pp0',4),('ipt',3),('blen',4),('debt',1),('vmode',1),('ismod',1),('resel',1),('pausef',1),('viewf',1),('fx',1),('sclev',1),('nsmp',1),('mhdr',2),('slen',1),('mord',2),('npat',1),('mstream',1),('clp',2),('nclt',1),('mcl',4),('mspeed',1),('pos',1),('mrow',1),('mbreak',1),('mend',1),('msmp',4),('mdur',4),('rowp',2),('rowpit',4),('rowsmp',4),('rf_off',1),('mr_ch',1),('mr_b2',1),('mr_b3',1),('mr_per',2),('mr_s',1),('mr_pit',1),('mr_dur',1),('p2t',2),('kwname',2),('kwkind',1),('sdrum',62),('db_old',1),('ceof',1),('strm',1),('cbendh',1),('cbaseh',1),('csec',2),('cendsec',2),('spos',3),('sidx',1),('slen3',3),('tcur',2),('tend',32),('tendo',32),('cendo',2),('climit',2),('outmode',1),('omode',1),('andv',1),('xorv',1),('xorm',1),('tmulv',2),('lbase',1)]
PBASE=0x7D60      # below this: what VZ-DECK itself keeps while a song plays
def player():
    s=rd('shell10.asm').split('\n')
    def cut(a,b):
        i=next(k for k,l in enumerate(s) if l.startswith(a+':')); j=next(k for k,l in enumerate(s) if k>i and l.startswith(b+':')); return '\n'.join(s[i:j])+'\n'
    a=PBASE; eq=[]
    for n,z in PB: eq.append('%s EQU 0x%04X'%(n,a)); a+=z
    assert a<=0x7FC0,hex(a)
    eq+=['BSS0 EQU %d'%PBASE,'BSSN EQU %d'%(a-PBASE)]
    K=dict(TMUL=int(round(65536*CPU/1e6/TLOOP)),TMULP=int(round(65536*CPU/1e6/(TLOOP+6))),GRC=26,FRC=8,KICKF=1051,KICKS=6,KICKN=120,SNRN=250,HATN=50,KICKC=200,SNRC=200,HATC=40,ROLLC=23,TRKC=5,MODTRIM=10,REFC=240,TBH=0xA2); K.update(json.load(open('consts.json')))
    eq+=['%s EQU %d'%kv for kv in K.items()]
    ft=','.join(str(int(round(440*2**((108+k-69)/12)*65536/(CPU/TLOOP)))) for k in range(12))
    src='\n'.join(eq)+'\n'+rd('pmain.asm')+cut('outset','s_out')+cut('s_otag','readdir')+cut('ptheme','savepos')+cut('putc','icon')+'s_load: DB "LOADING ",0\n'+rd('player.asm')+'\nftab: DW '+ft+'\n'+rd('modvis.asm')
    c,y=assemble(src,0x8000)
    assert y['blk_src']<=0x9A00 and y['blk_end0']<=0x6800,(hex(y['blk_src']),hex(y['blk_end0']))
    st,_=assemble('ORG 0xA000\nDI\nLD HL,0xA00F\nLD DE,0x8000\nLD BC,%d\nLDIR\nJP 0x8000\n'%len(c),0xA000); assert len(st)==15 and len(c)<0x1FF0,(len(st),len(c))
    for n in('PLAYMID','PLAYMOD'): open('out/%s.VZ'%n,'wb').write(hdr(n,0xA000)+st+c)
    json.dump(y,open('out/player.json','w')); print('player %d bytes, vars to %04X'%(len(c),a))
# ---------------------------------------------------------------- the icon bar: 128x16, four 32-pixel tabs
ICONS=['''
................
................
.33333..........
3333333.........
333333333333333.
333333333333333.
311111111111113.
311111111111113.
311111111111113.
311111111111113.
311111111111113.
333333333333333.
................
................
................
................''','''
................
.......33.......
.......33.......
......3333......
......3333......
.33333333333333.
..333333333333..
....33333333....
....33333333....
...3333..3333...
...333....333...
..33........33..
................
................
................
................''','''
................
.....222222.....
...222....222...
..22...11...22..
..2....11....2..
.22....11....22.
.2.....11.....2.
.2.....11111..2.
.2.....11111..2.
.22..........22.
..2..........2..
..22........22..
...222....222...
.....222222.....
................
................''','''
................
......1111......
..11..1111..11..
..111111111111..
...1111111111...
...1111..1111...
.11111....11111.
.1111......1111.
.1111......1111.
.11111....11111.
...1111..1111...
...1111111111...
..111111111111..
..11..1111..11..
......1111......
................''']
def bar():
    out=''
    ic=[i.strip().split('\n') for i in ICONS]
    for y in range(16):
        px=[0]*128
        for t in range(4):
            assert len(ic[t])==16 and len(ic[t][y])==16,(t,y)
            for x,c in enumerate(ic[t][y]): px[t*32+8+x]=0 if c=='.' else int(c)
        out+=('barpic: ' if y==0 else '        ')+'DB '+','.join(str(sum(px[b*4+j]<<(6-2*j) for j in range(4))) for b in range(32))+'\n'
    return out
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    new=max(os.path.getmtime(f) for f in('shell10.asm','pmain.asm','player.asm','modvis.asm','consts.json'))
    if not os.path.exists('out/PLAYMID.VZ') or os.path.getmtime('out/PLAYMID.VZ')<new or 'all' in sys.argv: player()
    if os.path.exists('shell.asm'):
        c,y=assemble(rd('shell.asm')+bar(),0x8000)
        assert y['LOWEND']<=0x9FE8,hex(y['LOWEND']); assert y['PEND']<=PBASE,hex(y['PEND']); assert 0x8000+len(c)<=0xB000; assert y['SEND']<=0xF700; assert y['kend']-y['kern']<=0x120
        open('out/SHELL.VZ','wb').write(hdr('VZ-DECK',0x8000)+c); json.dump(y,open('out/syms.json','w'))
        open('out/DECK.CFG','wb').write(b'VZDECK20'+bytes([0,0,0,0,1,1,4,1,0,0,0])+bytes(2048-19))
        print('shell %d bytes, end %04X; low part ends %04X; kept vars to %04X'%(len(c),0x8000+len(c),y['LOWEND'],y['PEND']))
