"""Generates the cycle-exact streaming kernels.

One packet = two TV fields.  A real VZ300's field is about 310 lines of 228 T (70,630-70,680 T), not the 312 the books say, and
may differ from machine to machine: so the kernel stops and waits for field sync at the end of EVERY field, with GUARD to spare.  The card never stops: every byte of the file is clocked in at a
fixed T-state, and the byte's position in the packet says what it is:
  latch byte   goes to the 6847/speaker latch at the NEXT moment one is due, two a line: colour set, graphics mode, the speaker's
               two bits and the cassette output's two.  In between a 4 T slot (s.slots: where they are) says what is heard; the
               player fills it in: NOP both, AND C (C = $39) the speaker alone, OR D (D = $69) the cassette output alone
  data byte    goes to the buffer, and from there to video RAM in the blanking
  token bytes  latch values kept back for the lines where the card is asked for its next sector
The output is the machine code plus a 'layout' that tells the encoder where every byte goes and when it is heard.
"""
import random
LINE = 228; FL = 310; FIELD = FL * LINE; PACKET = 2 * FIELD
SPI = 0x39
GUARD = 250             # every field's work is over at least this long before the next one is due
ENTRY_T = 53            # kernel's first instruction, T after field sync starts (HALT, IM 2, dispatcher)
ABASE = 0xFB00          # region A of every kernel starts here; region B and the token bytes end here
NEXTK = None            # set per kernel: first two bytes of its buffer
PIC = 118
# Lines where the picture goes from text to graphics or back.  The 6847 moves on a row early in the line and starts drawing at
# about T 58, so on a real VZ the switch has to land between (T 32-48); everywhere else T 26-60 will do.
SPLIT = {'HI': (PIC + 108, PIC + 108 + FL), 'CINE': (PIC + 48, PIC + 144, PIC + 48 + FL, PIC + 144 + FL), 'SEMI': ()}
CLO, CHI = 32, 48
SEED = {'HI': 115, 'CINE': 164, 'SEMI': 0}       # found by tools/pack.py: the ones that make the shortest code

class Kernel:
    SEQ = ('DDDLDDDL' 'DDDLDDDL' 'DDDLDDL') * 3; SEQ = SEQ[2:] + SEQ[:2]
    def __init__(s, name, org, a, b, nsec, sym, maxtok=900, seed=None):
        """a, b = (first row, rows): what is copied to the screen in field 1 and field 2"""
        s.seed = SEED[name] if seed is None else seed; s.why = ''; s.name, s.org, s.a, s.b, s.nsec, s.sym = name, org, a, b, nsec, sym
        s.crit = SPLIT[name]; s.lena, s.lenb = a[1] * 32, b[1] * 32
        best = None
        for tok in range(maxtok, 480, -20):         # the longest wait for the card that fits ...
            for s.bias in range(-8, 24):            # ... ending within a line of the next field sync
                for nm in (None, 1, 2):
                    nm = 70 if nm is None else s.nm + nm
                    try: s.gen(tok, nm)
                    except Over as e: s.why = e; break
                else:
                    if s.nm <= nm and GUARD <= PACKET - s.end <= GUARD + 240: best = tok; break
            if best: break
        if best is None: raise SystemExit('%s: does not fit (%s), end %d' % (name, s.why, PACKET - s.end))
        s.tokT = best
    # ---- low level
    def emit(s, t, *b): s.code += bytes(b); s.t += t
    def w16(s, v): s.code += bytes((v & 255, v >> 8 & 255))
    def pad(s, n):
        """at least n T, at most 3 more"""
        if n <= 0: return
        if n % 4 == 3 and n >= 7: s.emit(7, 0x06, 0); n -= 7
        while n > 0:
            if n >= 12: s.emit(12, 0x18, 0); n -= 12
            else: s.emit(4, 0); n -= 4
    def take(s, kind, val):
        if s.sb == 0: raise Over('byte taken across a sector end')
        s.layout.append((kind, val)); s.sb -= 1
    def slot(s): s.slots.append(len(s.code)); s.emit(4, 0)
    def L(s, slow=False):
        """the value that waits in A goes out, the next one comes in"""
        s.emit(12, 0xED, 0x59)                      # OUT (C),E
        s.slot()
        s.emit(7, 0x12); w = s.t - 2; s.lat.append(w)       # LD (DE),A
        k, i = s.wait
        if k == 'L': s.layout[i] = ('L', w)
        else: s.mt[i] = w
        if slow: s.emit(12, 0xED, 0x78)             # IN A,(C): 1 T more
        else: s.emit(11, 0xDB, SPI)
        s.wait = ('L', len(s.layout)); s.take('L', None)
    def prime(s):
        """a first value into A: off the card (27 T), or one kept back (13 T)"""
        if s.t < 200: s.emit(12, 0xED, 0x59); s.emit(4, 0); s.emit(11, 0xDB, SPI); s.wait = ('L', len(s.layout)); s.take('L', None)
        else: a = s.mbase + s.mi; s.mi += 1; s.emit(13, 0x3A); s.w16(a); s.wait = ('M', a)
    def unwait(s):
        if s.wait: assert s.wait[0] == 'L'; s.layout[s.wait[1]] = ('X', 0); s.wait = None
    def D(s):
        s.emit(28, 0xED, 0x59, 0xED, 0xA2)
        s.take('D', s.dptr); s.dptr += 1; s.dleft -= 1
    def X(s): s.emit(16, 0xED, 0x59, 0); s.take('X', 0)
    def P(s):
        src, dst = s.blits.pop(0)
        if s.sp != src: s.emit(10, 0x31); s.w16(src); s.sp = src
        s.emit(10, 0xE1); s.emit(16, 0x22); s.pat[dst] = len(s.code); s.w16(dst); s.sp += 2; s.hl = None
        ln = (s.t % FIELD) / LINE
        if PIC + 50 / 228 < ln < FL: raise Over('copy runs into the picture')
    def hlfix(s):
        if s.hl != 'D': s.emit(10, 0x21); s.w16(s.dptr); s.hl = 'D'
    # ---- where the latch writes belong
    def ln(s, w): return (w - 22) // LINE
    def room(s, cost):
        """can an op of this length go in before the next latch write is due?"""
        w = s.t + cost + 21
        if s.phase == 1: return s.ops < 3           # the line's 2nd write: after 3 ops or so
        return w <= (s.line + 1) * LINE + (CHI if s.line + 1 in s.crit else 50)
    def latch(s, f):
        if s.phase == 0: s.pad((s.line + 1) * LINE + (CLO if s.line + 1 in s.crit else s.lo) - (s.t + 21))
        f()
        if s.phase == 0: s.line += 1
        s.phase ^= 1; s.ops = 0
    # ---- the whole packet
    def gen(s, tok, nm):
        s.code = bytearray(); s.t = ENTRY_T; s.layout = []; s.lat = []; s.mt = {}; s.stubs = []; s.pat = {}; s.slots = []; s.wait = None
        s.tok = tok; s.sb = 512; s.sec = 0; s.mi = 0; s.phase = 1; s.ops = 0; s.line = ENTRY_T // LINE; s.hl = None; s.sp = None; s.lo = 26; s.slips = 0; s.mid = None; s.rnd = random.Random(s.seed)
        bufb = ABASE - s.lenb; s.mbase = bufb - nm; s.buf = s.mbase - 2
        s.dptr = s.buf; s.dleft = 2 + nm + s.lenb + s.lena
        V = 0x7000
        fa = [(ABASE + i, V + s.a[0] * 32 + i) for i in range(0, s.lena, 2)]
        fb = [(bufb + i, V + s.b[0] * 32 + i) for i in range(0, s.lenb, 2)]
        s.blits = fa; fbdone = False; s.prime()
        while True:
            if s.mid is None and s.t >= FIELD - GUARD - 130: s.midsync()
            if not fbdone and s.t >= FIELD and not s.blits:
                assert s.dptr >= ABASE, 'region B not read in time'
                s.blits = fb; fbdone = True
            if s.sb == 0:
                last = s.sec == s.nsec - 1
                s.token(tok, last)
                if last: break
                continue
            if s.blits and (s.t % FIELD) / LINE < PIC:
                kind, cost = 'P', 26 + (0 if s.sp == s.blits[0][0] else 10)
            elif s.dleft: kind, cost = 'D', 28 + (0 if s.hl == 'D' else 10)
            elif s.spare() > 0: kind, cost = 'X', 16
            else: kind, cost = 'I', 24              # nothing but time to fill
            if not s.room(cost): s.latch(s.L); continue
            # a loop?  9 lines = 51 data + 18 latch bytes, entered just after a line's first latch write
            if kind == 'D' and s.phase == 1 and s.ops == 0 and s.hl == 'D':
                n = min((s.dleft - 2) // 51, (s.sb - 2) // 69)
                if not fbdone: n = min(n, int((FIELD - GUARD - 123 - s.t) / (9 * LINE)))
                ph = s.lat[-1] - s.line * LINE
                bad = [c for c in s.crit if s.line < c <= s.line + 9 * n and not CLO <= s.looplat(c - s.line) + s.t - s.line * LINE <= CHI]
                if n >= 2 and 32 <= ph <= 36 and s.slips < 14 and s.rnd.random() < (.6 if bad else .12):     # slip a little: another loop start may suit the split lines
                    s.slips += 1; s.emit(*s.rnd.choice(((24, 0x18, 0, 0x18, 0), (12, 0x18, 0), (28, 0x18, 0, 0x18, 0, 0)))); s.ops += 1; continue
                if bad: n = min(n, (bad[0] - 1 - s.line) // 9)
                if n >= 2 and 32 <= ph <= 36: s.loop(n); continue
            if kind == 'X' and s.phase == 1 and s.ops == 0 and 32 <= s.lat[-1] - s.line * LINE <= 42 and s.sb >= 24 and s.spare() >= 18:
                n = min(s.sb // 11, s.spare() // 9)
                if s.t < FIELD: n = min(n, int((FIELD - GUARD - 60 - s.t) / LINE))
                if n >= 2: s.loopx(n); continue
            if kind == 'I' and s.phase == 1 and s.ops == 0 and 32 <= s.lat[-1] - s.line * LINE <= 42 and s.sb >= 6:
                n = min(s.sb // 2, 255)
                if s.t < FIELD: n = min(n, int((FIELD - GUARD - 60 - s.t) / LINE))
                else: n = min(n, int((PACKET - s.t) / LINE) - 12)
                if n >= 2: s.loopi(n); continue
            if kind == 'P': s.P()
            elif kind == 'D': s.hlfix(); s.D()
            elif kind == 'X': s.X()
            else: s.emit(24, 0x18, 0, 0x18, 0)
            s.ops += 1
            s.lo = 32 if s.dleft > 110 and s.sb > 150 else 26
        for c in s.crit:
            if not any(32 <= w - c * LINE <= 48 for w in s.lat): raise Over('split line %d' % c)
        s.nm = s.mi; s.tail()
        if s.dleft or s.blits or not fbdone: raise Over('data left')
    def looplat(s, j):
        """T from here, two bytes before the loop, to the first latch write of its j-th line (from line starts)"""
        t = 56 + 7; k = 0; w = []
        for ch in s.SEQ:
            if ch == 'D': t += 28
            else: k += 1; w.append(t + 21); t += 34 + (k in (3, 9))
        m = (j - 1) % 9 + 1; return w[2 * m - 1] - m * LINE
    def loop(s, n):
        s.D(); s.D(); s.emit(7, 0x06, 51 * n & 255); s.t0 = s.t      # (it ends with a byte, not a latch value: that would spoil the flags)
        # LD B,n moves the phase by 7 T: take it out of the loop's first pass
        top = len(s.code); start = s.t
        def body():
            k = 0
            for ch in s.SEQ:
                if ch == 'D': s.D()
                else:
                    k += 1; s.L(slow=k in (3, 9))
        code = None
        for i in range(n):
            mark = len(s.code); body(); s.emit(10, 0xC2); s.w16(s.org + top)
            if i: del s.code[mark:]; s.slots = [q for q in s.slots if q < mark]
            assert s.t == start + (i + 1) * 9 * LINE, s.t - start
        s.line += 9 * n; s.phase = 1; s.ops = 2
    def midsync(s):
        """the end of the first field: sleep until the next field sync, and go on from there"""
        s.emit(10, 0x31); s.w16(s.sym['STACK']); s.emit(10, 0x21); at = len(s.code); s.w16(0); s.emit(16, 0x22); s.w16(s.sym['nextk'])
        s.emit(4, 0xFB); s.emit(4, 0x76)            # EI / HALT: the interrupt goes to (nextk), as for a new packet
        if s.t > FIELD - GUARD: raise Over('first field too long')
        s.code[at:at + 2] = (s.org + len(s.code) & 65535).to_bytes(2, 'little')
        s.mid = s.t; s.t = FIELD + ENTRY_T; s.line = FL + ENTRY_T // LINE; s.phase = 1; s.ops = 0; s.hl = None; s.sp = None
    def loopx(s, n):
        """n lines of padding: 9 bytes thrown away and 2 latch bytes each"""
        s.emit(7, 0x06, n); top = len(s.code); start = s.t
        for i in range(n):
            mark = len(s.code)
            for ch in 'XXXXXLXXXX':
                s.L(True) if ch == 'L' else s.X()
            s.L(True); s.emit(4, 0x05); s.emit(10, 0xC2); s.w16(s.org + top)
            if i: del s.code[mark:]; s.slots = [q for q in s.slots if q < mark]
            assert s.t == start + (i + 1) * LINE, s.t - start - i * LINE
        s.line += n; s.phase = 1; s.ops = 0
    def spare(s):
        """bytes left in the packet that nothing needs"""
        left = (s.nsec - s.sec - 1) * 512 + s.sb
        lines = (PACKET - s.t - (s.nsec - s.sec) * (s.tok + 50)) / LINE
        return int(left - s.dleft - 2 * lines) + s.bias
    def loopi(s, n):
        """n lines of nothing but their 2 latch bytes"""
        s.emit(7, 0x06, n); top = len(s.code); start = s.t
        for i in range(n):
            mark = len(s.code)
            s.emit(76, *([0xE3] * 4)); s.L(); s.emit(48, *([0x18, 0] * 4)); s.emit(22, 0x18, 0, 0xC3); s.w16(s.org + len(s.code) + 2)
            s.L(); s.emit(4, 0x05); s.emit(10, 0xC2); s.w16(s.org + top)
            if i: del s.code[mark:]; s.slots = [q for q in s.slots if q < mark]
            assert s.t == start + (i + 1) * LINE, s.t - start - i * LINE
        s.line += n; s.phase = 1; s.ops = 0
    def token(s, dur, last):
        if s.mid is None and s.t + dur + 100 > FIELD - GUARD - 130: raise Over('a sector ends at the field sync')
        s.sec += 1; s.sb = 512; s.unwait()
        s.emit(12, 0xED, 0x59); s.emit(4, 0); s.emit(12, 0xED, 0x59)        # the two CRC bytes
        s.emit(8, 0xDD, 0x2D); s.emit(10, 0xCA); fix1 = len(s.code); s.w16(0)   # DEC IXL / JP Z: the run of sectors ends
        t0 = s.t; slots = []
        while s.t < t0 + dur - 48 or not slots:
            # either a poll (48 T) or a kept-back latch value (24 T)
            if s.phase == 1: due = s.ops >= 2
            else: due = s.t + 48 + 22 > (s.line + 1) * LINE + (CHI if s.line + 1 in s.crit else 50)
            if due:
                if s.phase == 0:
                    g = (s.line + 1) * LINE + (CLO if s.line + 1 in s.crit else 26) - (s.t + 22)
                    if g > 0: n = (g + 3) // 4; slots.append(('N', n)); s.t += 4 * n
                a = s.mbase + s.mi; s.mi += 1; s.t += 24; s.mt[a] = s.t - 2; s.lat.append(s.t - 2); slots.append(('M', a))
                if s.phase == 0: s.line += 1
                s.phase ^= 1; s.ops = 0
            else: slots.append(('W', 0)); s.t += 48; s.ops += 1
        fixes = []
        for i, (k, a) in enumerate(slots):
            if k == 'N': s.code += bytes(a)
            elif k == 'M': s.code += bytes((0x3A, a & 255, a >> 8, 0, 0x12)); s.slots.append(len(s.code) - 2)
            else:
                s.code += bytes((0, 0xED, 0x59, 0, 0xDB, SPI, 0xFE, 0xFE, 0xCA)); fixes.append((len(s.code), i)); s.w16(0)
        s.code += b'\xC3'; fix2 = len(s.code); s.w16(0)                     # no token: the slow way
        at = {}
        for i, (k, a) in enumerate(slots):
            at[i] = s.org + len(s.code)
            if k == 'N': s.code += bytes(a)
            elif k == 'M': s.code += bytes((0x3A, a & 255, a >> 8, 0, 0x12)); s.slots.append(len(s.code) - 2)
            else: s.code += bytes((0xE3, 0xE3, 0xC3)); s.w16(s.org + len(s.code) + 2)     # EX (SP),HL twice, JP $+3: 48 T of nothing
        at[len(slots)] = s.org + len(s.code)
        for p, i in fixes: s.code[p:p + 2] = (at[i + 1] & 65535).to_bytes(2, 'little')
        s.polls = len(fixes)
        s.stubs.append((fix1, fix2, s.org + len(s.code), s.t, s.hl == 'D' and s.dptr, s.sp))
        if not last: s.prime()
    def tail(s):
        end = []
        s.emit(10, 0x31); s.w16(s.sym['STACK'])
        s.emit(10, 0x21); s.w16(s.buf)                  # LD HL,(buf) would be 16; the routine does the rest
        s.emit(10, 0x01); s.w16(s.nsec)
        s.emit(10, 0xC3); s.w16(s.sym['ktail'])
        s.end = s.t + s.sym['KTAIL_T']
        for j, (f1, f2, res, t, dptr, sp) in enumerate(s.stubs):
            a = s.org + len(s.code) & 65535
            s.code[f1:f1 + 2] = a.to_bytes(2, 'little'); s.code[f2:f2 + 2] = a.to_bytes(2, 'little')
            s.code += b'\x31'; s.w16(s.sym['STACK'])    # LD SP,STACK
            s.code += b'\x06' + bytes([j + 1])          # LD B,sectors done
            s.code += b'\xCD'; s.w16(s.sym['slow'])     # CALL slow: comes back SLOW_T after a field sync
            d = t % FIELD - s.sym['SLOW_T'] - 10 - 10 - 10 - 10
            while d < 60: d += FIELD
            # 24 T a turn
            n, r = divmod(d, 24)       # DEC HL 6, LD A,H 4, OR L 4, JP NZ 10
            while r in (1, 2, 3, 5): n -= 1; r += 24
            s.code += b'\x21'; s.w16(n); lp = s.org + len(s.code)
            s.code += b'\x2B\x7C\xB5\xC2'; s.w16(lp)
            while r:
                if r == 6: s.code += b'\x23'; r -= 6    # INC HL
                elif r % 4 == 0: s.code += b'\0'; r -= 4
                elif r % 4 == 2: s.code += b'\x23'; r -= 6
                elif r % 4 == 3: s.code += b'\x3E\0'; r -= 7
                elif r == 9: s.code += b'\xED\x5F'; r -= 9
                else: s.code += b'\x3E\0'; r -= 7
            s.code += b'\x21'; s.w16(dptr or 0)
            s.code += b'\x31'; s.w16(sp if sp is not None else 0)
            s.code += b'\xC3'; s.w16(res)

class Over(Exception): pass

# name: (region A, region B, sectors)
KINDS = {'HI': ((0, 44), (44, 20), 7), 'SEMI': ((0, 16), (0, 16), 5), 'CINE': ((4, 32), (4, 32), 7)}

def build(org, sym):
    out = {}
    for n, (a, b, ns) in KINDS.items():
        k = Kernel(n, org, a, b, ns, sym); out[n] = k; org += len(k.code)
    return out

if __name__ == '__main__':
    ks = build(0x9000, dict(STACK=0x7F00, ktail=0x8100, KTAIL_T=150, slow=0x8200, SLOW_T=200, nextk=0x7BBC))
    for k in ks.values():
        p = [(w - 22) % LINE + 22 for w in k.lat]
        g = [b - a for a, b in zip(k.lat, k.lat[1:])]
        print(k.name, 'code', len(k.code), 'token T', k.tokT, 'polls', k.polls, 'end', PACKET - k.end, 'latches', len(k.lat), 'gaps', min(g), max(g),
              'bytes', len(k.layout), {c: sum(1 for x in k.layout if x[0] == c) for c in 'LDX'}, 'nm', k.nm)
