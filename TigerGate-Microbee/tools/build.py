"""build.py - art, stages, tunes, program and the bootable disk release/TIGER.DS8

  py tools/build.py            everything (about half a minute)
  py tools/build.py --code     the program only, with the data of the last full build"""
import pickle, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from zasm import Asm, AsmError
ROOT = Path(__file__).resolve().parents[1]; BUILD = ROOT / 'build'; BUILD.mkdir(exist_ok=True); SYSTEM = ROOT / 'resources'
STORE, NSTORE = 8, 10       # blocks of packed data; then the working ones
BLK = dict(BW=18, BT=19, BH0=20, BH1=21, BF0=22, BF1=23, BG0=24, BG1=25)
COUNTER, RETREAT, FEINT, RHYTHM, HEAVY, BOSS = 1, 2, 4, 8, 16, 32
# the VZ300 game's script (scroll position, kind, number) and opponents:
# health, pause, evades, guards, which of the two, flags, entrance, extra damage
GAME = [(['keeper', 'keeper'], [(22, 0, 0), (62, 0, 1)], [(8, 18, 5, 5, 0, 0, 0, 0), (8, 14, 15, 15, 0, 0, 0, 0)]),
        (['guard', 'guard'], [(14, 0, 0), (42, 0, 1), (70, 0, 2)], [(10, 13, 35, 25, 0, 0, 0, 0), (10, 11, 40, 30, 0, 0, 0, 0), (12, 9, 45, 35, 0, 0, 0, 0)]),
        (['monk', 'monk'], [(52, 0, 0)], [(12, 10, 15, 60, 0, COUNTER, 1, 0)]),
        (['scout', 'scout'], [(4, 1, 0), (46, 2, 0), (64, 0, 0)], [(10, 7, 50, 20, 0, RETREAT, 2, 0)]),
        (['guard', 'oni'], [(40, 0, 0), (40, 0, 1), (40, 0, 2)], [(8, 11, 40, 30, 0, 0, 0, 0), (8, 9, 45, 35, 0, 0, 0, 0), (22, 12, 10, 30, 1, HEAVY, 3, 1)]),
        (['kuro', 'kuro'], [(40, 0, 0)], [(20, 8, 45, 40, 0, FEINT | RHYTHM | BOSS, 4, 0)])]


def port(b): return ((b & 28) << 3) | ((b & 3) ^ 2) | 4
def db(v): return ' db ' + ','.join(str(x) for x in v)


def tables(D):
    import fighters
    T = ['%s equ %d' % (n, i) for i, n in enumerate('BLACK RED GREEN BROWN BLUE MAGENTA TEAL GREY DARK SALMON LIME YELLOW SKY PINK CYAN WHITE'.split())]
    T += ['F_%s equ %d' % (p[0], i) for i, p in enumerate(fighters.POSES)] + ['%s equ %d' % (n, port(b)) for n, b in BLK.items()]
    T += ['%s equ %d' % (e[0], i) for i, e in enumerate(D['ent'])]; n8 = len(D['store']) // 8192; assert n8 <= NSTORE * 4, n8
    t = D['ent'][0]
    T += ['STORE0 equ %d' % port(STORE), 'STORERECS equ %d' % (n8 * 64), 'TITLE8 equ %d' % ((t[2] + t[4] + 8191) // 8192), 'ST_LEN equ 12']
    T += ['store_ports:', db(port(STORE + i) for i in range(NSTORE + 1)), 'ast_tab:']
    for n, b, a, raw, ln in D['ent']: T += [' db %d' % port(STORE + b), ' dw %d' % a]
    T.append('stage_tab:')
    for i, s in enumerate(D['info'], 1): T += [db([s['na'], s['nf'], s['period'], s['split'], s['fcol'], s['part']]), ' dw scr%d,lev%d,mus_play%d' % (i, i, i)]
    T.append('foe_tab:'); ix = {e[0]: i for i, e in enumerate(D['ent'])}
    for foes, scr, lev in GAME: T.append(db(ix['FIG_%s0' % f.upper()] for f in foes))
    for i, (foes, scr, lev) in enumerate(GAME, 1): T += ['scr%d:' % i, db([b for e in scr for b in e] + [255]), 'lev%d:' % i, db(b for l in lev for b in l)]
    return '\n'.join(T) + '\n' + D['music']


def disk(files):
    """a bootable DS80 disk: the Premium Plus CP/M system tracks, 4K blocks, 3:1 skew"""
    tracks = (SYSTEM / 'boot_tracks.bin').read_bytes(); assert len(tracks) == 20480
    lg = bytearray([0xE5]) * 819200; blk = 1; ent = 0
    for name, d in files.items():
        for part in range(0, max(1, len(d)), 65536):
            ch = d[part:part + 65536]; n = (len(ch) + 127) // 128; k = (len(ch) + 4095) // 4096
            e = bytearray(32); a, b = name.split('.'); e[1:12] = (a.ljust(8) + b.ljust(3)).encode()
            ext = part // 16384 + (n - 1) // 128; e[12] = ext % 32; e[14] = ext // 32; e[15] = (n - 1) % 128 + 1
            e[16:16 + k] = bytes(range(blk, blk + k)); o = 20480 + ent * 32; lg[o:o + 32] = e
            o = 20480 + blk * 4096; lg[o:o + len(ch)] = ch; blk += k; ent += 1
    assert blk <= 195 and ent <= 128
    image = bytearray(tracks) + bytearray(819200 - 20480)
    for t in range(20480, 819200, 5120):
        for i, j in enumerate((1, 4, 7, 0, 3, 6, 9, 2, 5, 8)): image[t + j * 512:t + (j + 1) * 512] = lg[t + i * 512:t + (i + 1) * 512]
    return image


def main():
    cache = BUILD / 'data.pickle'
    if '--code' in sys.argv and cache.exists(): D = pickle.loads(cache.read_bytes())
    else:
        import packs
        D = packs.everything(); cache.write_bytes(pickle.dumps(D))
    (BUILD / 'tables.inc').write_text(tables(D)); (BUILD / 'font.bin').write_bytes(D['font'])
    z = Asm(str(ROOT / 'src/main.asm'))
    try: z.assemble()
    except AsmError as e: sys.exit('error: %s' % e)
    s = z.syms; com = bytes(z.mem[0x100:s['himg']]) + bytes(z.mem[s['HORG']:s['hcode_end']])
    (BUILD / 'TIGER.COM').write_bytes(com)
    (BUILD / 'tiger.sym').write_text('\n'.join('%s: EQU 0x%04X' % (k, v) for k, v in s.items() if '.' not in k and 0 <= v < 65536) + '\n')
    (ROOT / 'release').mkdir(exist_ok=True)
    (ROOT / 'release/TIGER.DS8').write_bytes(disk({'CCP.SYS': (SYSTEM / 'CCP.SYS').read_bytes(), 'TIGER.COM': com, 'TIGER.DAT': D['store'], 'TIGER.HI': bytes(128)}))
    print('program %d bytes: 0100-%04X, variables to %04X; engine %04X-%04X, variables to %04X' % (len(com), s['himg'], s['vars_end'], s['HORG'], s['hcode_end'], s['hvars_end']))


if __name__ == '__main__': main()
