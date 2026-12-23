"""The title film's player and file format (from Superbikes VZ300, where it runs on the real machine).  See film.py.

The file:  units 0-3 (8 KB): the player, loaded at $C800 in upper bank 0;
           then one block of 3072 bytes (6 sectors) for each picture, read with a
           single CMD18 from unit 4 to the end (the file must be in one piece).

Every picture lasts two fields (25.09 a second).  In the first field's vertical
blank the player copies the picture (128 x 56, VRAM rows 4-59) to the screen;
the rest of the two fields it reads the next block from the card.  All the time
it writes the latch from a ring of samples: the speaker's three levels (bits 0
and 5) and, because a whole latch byte goes out each time, the colour set too,
so the colour set can change from row to row (8 colours on the screen).

A block: 1792 bytes of picture and 1280 latch bytes, the sound of its own two
fields.  Even blocks are picture then sound, odd ones sound then picture: memory
holds RINGB | VBUF | RINGA, so each block lands in one straight run.
"""
import os, subprocess, sys, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZASM = os.path.join(HERE, 'z80asm.py')

CLOCK = 3546894
FIELD = 70680                   # T-states a field, as VZonPC (a real VZ300: about 70630)
FRAME = 2 * FIELD
LINE = 228
PIC_LINE = 118                  # the first picture line of a field
PIX_T0, PIX_T1 = 58, 185        # where on a line the 6847 draws

ROW0, NROWS = 4, 56             # the film's rows of the screen
VBYTES = NROWS * 32             # 1792
NAUD = 1280                     # latch bytes a block
BLOCK = VBYTES + NAUD           # 3072 = 6 sectors
NSEC = 6
ESEC = 168                      # samples a sector while reading (even)
NCOPY = 176                     # samples during the copy
TBLIT_MAX = 26660               # the copy must end before the picture (line 118 = 26904 T) less the start's jitter
SPARE = 24                      # latch bytes a block must have over.  A real card makes the player wait for sectors, and each
                                # wait can use up another; past the end lie picture bytes, which put the 6847 in text mode
                                # as the field ends: black borders above and below, every other field
NSLOW = 4                       # pairs of samples played while waiting for one late sector, at most
CODE = 0xC800
RINGB, VBUF, RINGA = 0xE500, 0xEA00, 0xF100
assert RINGB + NAUD == VBUF and VBUF + VBYTES == RINGA and RINGA + NAUD <= 0xF800
CODEUNITS = 4
LATCH = 0x6800
SPI = 0x39
BAR = 0xAA                      # the bars above and below: blue

def lat(level, css):
    """a latch byte: graphics mode, colour set, the speaker at -1, 0 or +1"""
    return 0x08 | (css << 4) | (0x01 if level > 0 else 0x20 if level < 0 else 0x00)

# ---------------------------------------------------------------- the player
PADS = [('nop', 4), ('ld r,a', 9), ('jp $+3', 10), ('ld (padv),a', 13)]   # change no flag, no register that matters
def pad(t):
    """fillers taking t T-states (or as near as they can, never less than 4 off): [(asm, T)]"""
    best = {0: []}
    for v in range(1, t + 1):
        for a, n in PADS:
            if v - n in best and (v not in best or len(best[v - n]) + 1 < len(best[v])): best[v] = best[v - n] + [(a, n)]
    v = max(k for k in best if k <= t)
    return best[v]

def player(nframes):
    """the player's source, and the times (from the copy's start) of its latch writes in a picture's two fields"""
    A = []                       # source lines
    tl = []                      # the main path: emit times
    clk = [0]
    def op(s, t, wr=None):       # wr: T into the instruction of its latch write
        A.append('            ' + s)
        if wr is not None: tl.append(clk[0] + wr)
        clk[0] += t
    def lab(s): A.append(s + ':')
    def raw(s): A.append(s)
    raw('            org $%04X' % CODE)
    raw('LATCH       equ $6800\nSPI         equ $39')
    raw('RINGB       equ $%04X\nVBUF        equ $%04X\nRINGA       equ $%04X' % (RINGB, VBUF, RINGA))
    lab('player')
    for s in ('push ix', 'push iy', 'ld (savesp),sp',
              'ld a,b', 'ld (jm1+1),a', 'ld a,c', 'ld (jm2+1),a', 'ld (jm3+1),a',     # B, C: joystick bits to ignore ($FF: there is none)
              'ld hl,$7000', 'ld de,$7001', 'ld bc,2047', 'ld (hl),%d' % BAR, 'ldir',
              'ld hl,RINGB', 'ld de,RINGB+1', 'ld bc,%d' % (NAUD - 1), 'ld (hl),%d' % lat(0, 0), 'ldir',
              'ld hl,RINGA', 'ld (segplay),hl', 'ld hl,RINGB', 'ld (segalt),hl',
              'ld hl,RINGB', 'ld (dest),hl', 'ld hl,VBUF', 'ld (destalt),hl',
              'ld hl,%d' % nframes, 'ld (fleft),hl',
              'ld hl,initdone', 'ld (secend+1),hl',
              'ld iy,LATCH', 'ld sp,RINGB', 'ld hl,VBUF', 'ld c,SPI', 'ld a,$FF', 'ld ixl,%d' % NSEC):
        raw('            ' + s)
    # the card's first answer can take a while: wait for it here, silently
    raw('            push hl\n            ld hl,0')
    lab('.first')
    raw('            out (SPI),a\n            in b,(c)\n            inc b\n            inc b\n            jr z,.go\n'
        '            dec hl\n            ld a,h\n            or l\n            ld a,$FF\n            jr nz,.first\n'
        '            pop hl\n            ld a,2\n            jp exit')
    lab('.go')
    raw('            pop hl\n            jp tokback')
    lab('initdone')
    raw('            ld hl,tail\n            ld (secend+1),hl')
    lab('.s1')
    raw('            ld a,(LATCH)\n            rlca\n            jr nc,.s1')
    lab('.s2')
    raw('            ld a,(LATCH)\n            rlca\n            jr c,.s2\n            jp blit')
    # ---- the copy, in the vertical blank
    lab('blit')
    op('ld sp,VBUF', 10)
    op('ld bc,(segplay)', 20)
    op('ld de,LATCH', 10)
    pairs = VBYTES // 2
    addr = 0x7000 + ROW0 * 32
    # the samples spread evenly over the copy: as many as fit before the picture starts
    at = set(int(i * pairs / NCOPY) for i in range(NCOPY))
    for k in range(pairs):
        if k in at:
            op('ld a,(bc)', 7)
            op('ld (de),a', 7, 5)
            op('inc c', 4)                      # (a segment starts on a page: the copy's samples stay in it)
        op('pop hl', 10)
        op('ld ($%04X),hl' % (addr + 2 * k), 16)
    tblit = clk[0]
    assert tblit <= TBLIT_MAX, tblit
    op('ld h,b', 4); op('ld l,c', 4); op('ld sp,hl', 6)
    op('ld hl,(segalt)', 16); op('ld de,(segplay)', 20); op('ld (segplay),hl', 16); op('ld (segalt),de', 20)
    op('ld hl,(destalt)', 16); op('ld de,(dest)', 20); op('ld (destalt),de', 20); op('ld (dest),hl', 16); op('ex de,hl', 4)
    op('ld c,SPI', 7); op('ld a,$FF', 7); op('ld ixl,%d' % NSEC, 11)
    # ---- a sector (the same code six times)
    sec0 = clk[0]; tl0 = len(tl)
    lab('sector')
    op('out (SPI),a', 11); op('in e,(c)', 12); op('inc e', 4); op('inc e', 4); op('jp nz,tokslow', 10)
    lab('tokback')
    op('pop de', 10)
    at = [int((i + .5) * 512 / ESEC) for i in range(ESEC)]
    e = 0
    for b in range(512):
        op('out (SPI),a', 11); op('ini', 16)
        while e < ESEC and at[e] == b:
            if e % 2 == 0: op('ld (iy+0),e', 19, 17)
            else:
                op('ld (iy+0),d', 19, 17)
                if e < ESEC - 1: op('pop de', 10)
            e += 1
    assert e == ESEC and ESEC % 2 == 0
    op('out (SPI),a', 11); op('in e,(c)', 12); op('out (SPI),a', 11); op('in e,(c)', 12)
    op('dec ixl', 8); op('jp nz,sector', 10)
    tsec = clk[0] - sec0
    secemits = [t - sec0 for t in tl[tl0:]]
    lab('secend')
    op('jp tail', 10)
    # (the main path's model: sector repeated)
    clk[0] = sec0 + NSEC * tsec + 10
    tl[:] = tl[:tl0] + [sec0 + s * tsec + t for s in range(NSEC) for t in secemits]
    # ---- after the block: a key? the end? then wait for the next picture's field
    lab('tail')
    op('ld a,(LATCH)', 13); op('and $3F', 7); op('cp $3F', 7); op('jp nz,keyx', 10)
    op('in a,($2C)', 11); lab('jm1'); op('or $F0', 7); op('inc a', 4); op('jp nz,keyx', 10)
    op('in a,($2E)', 11); lab('jm2'); op('or $EF', 7); op('inc a', 4); op('jp nz,keyx', 10)
    op('in a,($2D)', 11); lab('jm3'); op('or $EF', 7); op('inc a', 4); op('jp nz,keyx', 10)
    op('ld hl,(fleft)', 16); op('dec hl', 6); op('ld (fleft),hl', 16); op('ld a,h', 4); op('or l', 4); op('jp z,done', 10)
    # (how many pairs of samples are left: a card that kept us waiting may make this picture last a field longer)
    op('ld hl,(segplay)', 16); op('ld de,%d' % (NAUD - 2), 10); op('add hl,de', 11); op('or a', 4); op('sbc hl,sp', 15)
    op('srl h', 8); op('rr l', 8); op('ld a,l', 4); op('ld ixh,a', 8)
    op('pop de', 10)
    twait = clk[0]
    S = round(tsec / ESEC)                       # the reading's beat: waiting keeps it
    POLL = [('ld a,(LATCH)', 13), ('rlca', 4), ('jp nc,blit', 10)]
    half1 = [('ld (iy+0),e', 19)] + POLL + POLL
    half1 += [('dec ixh', 8), ('jp z,hold', 10)]
    half1 += pad(S - sum(t for a, t in half1))
    half2 = [('ld (iy+0),d', 19), ('pop de', 10)] + POLL + POLL
    half2 += pad(S - 10 - sum(t for a, t in half2)) + [('jp wait', 10)]
    lab('wait')
    w = dict(polls=[], it=0)
    for a, t in half1 + half2:
        if a.startswith('ld (iy+0),e'): w['e'] = w['it'] + 17
        if a.startswith('ld (iy+0),d'): w['d'] = w['it'] + 17
        if a == 'ld a,(LATCH)': w['polls'].append(w['it'] + 11)
        raw('            ' + a); w['it'] += t
    w['go'] = 4 + 10 + 2                         # from the look to the copy: rlca, jp, and the read's place
    lab('hold')                                  # no samples left: the level stays, and above all graphics mode stays
    raw('            ld a,(LATCH)\n            rlca\n            jr c,hold\n            jp blit')
    # ---- a late sector: keep the sound going, at the same beat, while the card gets there (but not for long:
    # what is played here is not there for the end of the picture)
    lab('tokslow')
    raw('            ld ixh,%d' % NSLOW)
    lab('.t')
    h1 = [('pop de', 10), ('ld (iy+0),e', 19), ('out (SPI),a', 11), ('in b,(c)', 12), ('inc b', 4), ('inc b', 4), ('jp z,.f1', 10)]
    h1 += pad(S - sum(t for a, t in h1))
    h2 = [('ld (iy+0),d', 19), ('out (SPI),a', 11), ('in b,(c)', 12), ('inc b', 4), ('inc b', 4), ('jp z,tokback', 10), ('dec ixh', 8)]
    h2 += pad(S - 10 - sum(t for a, t in h2)) + [('jp nz,.t', 10)]
    for a, t in h1 + h2: raw('            ' + a)
    raw('            ld ixh,0')
    lab('.h')
    for a, t in [('out (SPI),a', 11), ('in b,(c)', 12), ('inc b', 4), ('inc b', 4), ('jp z,tokback', 10)] + pad(360) + [('dec ixh', 8), ('jp nz,.h', 10)]: raw('            ' + a)
    raw('            ld a,2\n            jp exit')
    lab('.f1')
    raw('            ld (iy+0),d\n            jp tokback')
    lab('keyx')
    raw('            ld a,1\n            jp exit')
    lab('done')
    raw('            xor a')
    lab('exit')
    raw('            ld sp,(savesp)\n            pop iy\n            pop ix\n            ret')
    for v in ('savesp', 'segplay', 'segalt', 'dest', 'destalt', 'fleft', 'padv'):
        raw('%-12sdw 0' % (v + ':'))
    raw('codeend:')
    model = dict(emits=tl, tblit=tblit, twait=twait, tsec=tsec, wait=w, beat=S)
    return '\n'.join(A) + '\n', model

def assemble(src):
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    a = os.path.join(ROOT, 'build', 'titleplay.asm'); b = os.path.join(ROOT, 'build', 'titleplay.bin')
    open(a, 'w').write(src)
    subprocess.check_call([sys.executable, ZASM, a, b, os.path.join(ROOT, 'build', 'titleplay.sym')])
    code = open(b, 'rb').read()
    assert CODE + len(code) <= RINGB, 'the player is too big: %d' % len(code)
    return code

# ---------------------------------------------------------------- when each latch write happens
ENC_FILT = [(6000, 3, 1.0), (13000, 2, 1.0)]   # how the error is weighed: most of what is heard (a 3-level tune has little to hide)
FIELD_ENC = 70655                # the field the sound is made for: between VZonPC (70680) and a real VZ300 (70630)
def schedule(model, nframes, field=None):
    """every latch write of the film: (time from the first picture's field sync, picture, index in its block)"""
    field = field or FIELD_ENC
    w = model['wait']; P = sorted(w['polls'])
    out = []
    t0 = 25                                     # the first copy: soon after the sync
    fs = 0
    for j in range(nframes):
        start = fs + t0
        n = 0
        for t in model['emits']:
            out.append((start + t, j, n)); n += 1
        nfs = fs + 2 * field
        base = start + model['twait']
        it = 0; done = False
        while not done:                         # the waiting loop, until it sees the next sync
            b = base + it * w['it']
            ev = sorted([(w['e'], 'w'), (w['d'], 'w')] + [(p, 'p') for p in P])
            for tt, kind in ev:
                if kind == 'w': out.append((b + tt, j, n)); n += 1
                elif b + tt >= nfs: t0 = b + tt + w['go'] - nfs; done = True; break
            it += 1
        assert n <= NAUD - SPARE, 'picture %d needs %d samples' % (j, n)
        fs = nfs
    return out

# ---------------------------------------------------------------- the sound: three levels, shaped noise
def expm(M):
    nrm = np.abs(M).sum(1).max(); j = max(0, int(np.ceil(np.log2(nrm + 1e-30))) + 1); X = M / 2 ** j
    E = np.eye(len(M)); term = np.eye(len(M))
    for i in range(1, 20): term = term @ X / i; E = E + term
    for _ in range(j): E = E @ E
    return E

def butter_ss(order, wc):
    """an analogue Butterworth low-pass as a state space (what the ear and the little speaker hear)"""
    k = np.arange(1, order + 1); poles = wc * np.exp(1j * np.pi * (2 * k + order - 1) / (2 * order))
    a = np.real(np.poly(poles)); n = order
    A = np.zeros((n, n)); A[0, :] = -a[1:]; A[1:, :-1] = np.eye(n - 1)
    B = np.zeros(n); B[0] = 1; C = np.zeros(n); C[-1] = wc ** n
    return A, B, C

def encode(sound, rate, times, K=32, fc=3500, order=3, filt=None):
    """sound: floats -1..1 at rate; times: the latch writes (T).  -> a level (-1/0/+1) for each write, chosen by
    a trellis (K paths) so the sound through a low-pass at fc is as close as it can be"""
    ts = np.array(times, float) / CLOCK
    cs = np.concatenate([[0], np.cumsum(sound)]) / rate
    def area(t):
        i = np.clip(t * rate, 0, len(sound) - 1); k = np.floor(i).astype(int)
        return cs[k] + (i - k) * sound[k] / rate
    ends = np.append(ts[1:], ts[-1] + (ts[-1] - ts[-2]))
    xm = (area(ends) - area(ts)) / (ends - ts)
    # the error is heard through W: a sum of low-passes [(fc, order, gain)] (one state vector, block by block)
    filt = filt or [(fc, order, 1.0)]
    n = sum(o for f, o, g in filt)
    A = np.zeros((n, n)); B = np.zeros(n); C = np.zeros(n); i = 0
    for f, o, g in filt:
        a_, b_, c_ = butter_ss(o, 2 * np.pi * f)
        A[i:i + o, i:i + o] = a_; B[i:i + o] = b_.ravel(); C[i:i + o] = g * c_.ravel(); i += o
    dq = np.round((ends - ts) * CLOCK).astype(int); cache = {}
    S = np.zeros((1, n)); cost = np.zeros(1); back = []
    ys = np.array([-1., 0., 1.])
    for k in range(len(ts)):
        di = dq[k]
        if di not in cache:
            M = np.zeros((n + 1, n + 1)); M[:n, :n] = A; M[:n, n] = B
            E = expm(M * (di / CLOCK)); cache[di] = (E[:n, :n].T.copy(), E[:n, n].copy())
        AdT, Bd = cache[di]
        Sn = (S @ AdT)[:, None, :] + (xm[k] - ys)[None, :, None] * Bd[None, None, :]
        y = Sn @ C
        flat = (cost[:, None] + y * y * di).ravel()
        idx = np.argpartition(flat, K)[:K] if len(flat) > K else np.arange(len(flat))
        p, c = np.divmod(idx, 3)
        S = Sn[p, c]; cost = flat[idx] - flat[idx].min()
        back.append((p.astype(np.int16), (c - 1).astype(np.int8)))
    i = int(np.argmin(cost)); lv = np.zeros(len(ts), np.int8)
    for k in range(len(ts) - 1, -1, -1):
        p, c = back[k]; lv[k] = c[i]; i = p[i]
    return lv

def playback(levels, times, rate=44100, n=None):
    """what the speaker does, at rate (for checking and the preview)"""
    ts = np.array(times, float) / CLOCK
    n = n or int(ts[-1] * rate) + 1
    edges = np.arange(n + 1) / rate
    lv = levels.astype(float)
    # level at any time: the last write's
    cum = np.concatenate([[0], np.cumsum(lv[:-1] * np.diff(ts))])
    def area(t):
        k = np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 1)
        return cum[k] + lv[k] * (t - ts[k])
    a = area(edges)
    return np.diff(a) * rate

# ---------------------------------------------------------------- the picture
def pack(pic):
    """56 x 128 colours 0-3 -> 1792 bytes"""
    p = pic.astype(np.uint8)
    return ((p[:, 0::4] << 6) | (p[:, 1::4] << 4) | (p[:, 2::4] << 2) | p[:, 3::4]).tobytes()

def css_at(t, j, rowsets, tblit_end):
    """the colour set the latch should hold at time t (from the film's first sync) of picture j"""
    fr = 2 * FIELD_ENC                          # (the schedule's picture: it re-syncs every picture)
    tf = t - (t // fr) * fr                     # into the picture's two fields
    tau = tf % FIELD_ENC
    line, x = divmod(tau, LINE)
    if line < PIC_LINE: r = ROW0 if tf < tblit_end else 0
    else:
        if x > PIX_T1: line += 1
        r = min(63, max(0, (line - PIC_LINE) // 3))
    return int(rowsets[j][r])

def _enc(a):
    sound, rate, times, warm = a
    return encode(sound, rate, times, K=24, filt=ENC_FILT)[warm:]


def build(out, frames, sound, rate):
    """frames: a list of (pic 56x128, rowset 64) ; sound at rate"""
    from concurrent.futures import ProcessPoolExecutor
    n = len(frames)
    src, model = player(n)
    code = assemble(src)
    sch = schedule(model, n)
    times = [s[0] for s in sch]
    N = len(times); parts = 6; cut = [N * i // parts for i in range(parts + 1)]; warm = 600
    jobs = [(sound, rate, times[max(0, cut[i] - warm):cut[i + 1]], min(warm, cut[i])) for i in range(parts)]
    with ProcessPoolExecutor(4) as ex: lv = np.concatenate(list(ex.map(_enc, jobs)))
    blocks = [bytearray([lat(0, 0)] * NAUD) for _ in range(n)]
    tbe = model['tblit'] + 60; sets = [f[1] for f in frames]
    for (t, j, i), y in zip(sch, lv):
        blocks[j][i] = lat(int(y), css_at(t, j, sets, tbe))
    used = {}
    for (t, j, i) in sch: used[j] = i + 1
    for j in range(n):                          # (unused tail: hold the last)
        for i in range(used[j], NAUD): blocks[j][i] = blocks[j][used[j] - 1]
    data = bytearray(code.ljust(CODEUNITS * 2048, b'\0'))
    for j, (pic, rs) in enumerate(frames):
        v = pack(pic)
        data += (v + bytes(blocks[j])) if j % 2 == 0 else (bytes(blocks[j]) + v)
    open(out, 'wb').write(data)
    print('film: %d pictures (%.1f s), %.2f MB; player %d bytes, copy %d T, block read %d T; %d-%d samples a picture' %
          (n, n * FRAME / CLOCK, len(data) / 1e6, len(code), model['tblit'], model['tsec'] * NSEC, min(used.values()), max(used.values())))
    return dict(model=model, sch=sch, levels=lv, times=times)
