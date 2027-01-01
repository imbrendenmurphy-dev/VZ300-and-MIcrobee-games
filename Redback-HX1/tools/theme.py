"""REDBACK's own music, for the films that stream their sound (src/reel.asm): opening, story, the jingle when a flight is done, the two scenes between the worlds.
The player is Fox Force Five's; the sound is not, and must not drift back to it (the user asked for a title of its own):
  twelve to the bar, rolling in threes like the blades; a lead that swells, glides and sings, two pulses by turns wide and narrow (so an octave lies under it); its tape echo in the rests;
  a bass that growls (a fast pulse started afresh by a slow one, falling through each note); electric toms, a gated snare.
Two voices, each +-1/2, add up to exactly what the speaker can play: -1, 0, +1.  Nothing is rounded, so nothing fizzes.  Loudness is a pulse's width.
Nothing may cut into the tune: voice A is the lead, and other sounds only where it rests; voice B is one written line, bass and drums by turns.  `take` stops the build if two sounds want a voice at once.
A bar is 48 pictures, a step 4.    py tools/theme.py  -> build/mus_*.wav, and how sharp each is"""
import numpy as np, sys
PIC = 141360 / 3546894.; BAR = 48; ST = 4 * PIC; FS = 3546894 / 114.; N_ = 'C C# D D# E F F# G G# A A# B'.split()
midi = lambda s: N_.index(s[:-1]) + 12 * int(s[-1]) + 12
hz = lambda m: 440. * 2 ** ((m - 69) / 12)
def snap(f): n = FS / f; return FS / (round(n * 2) / 2 if n < 80 else round(n))          # whole steps of the speaker: no whine beside the note
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
# the line of bass and drums: 1 5 8 the bass (root, fifth, octave), K the same struck like a drum, S snare, h a tick, T M L toms, r the blades, X a blast, . goes on, - nothing
ROLL = 'K h 1 S 1 1 K h 1 S 1 8'; ROL2 = 'K h 1 S 1 5 K 1 1 S 8 5'; FILL = 'K h 1 S 1 1 T T M M L L'; HALF = 'K . 1 - h 1 S . 1 - h 8'; STAB = 'K - K - h 1 S - K - h 8'; SOFT = '1 . 1 1 . 1 5 . 5 8 . 5'; BLADE = 'r - r r - r r - r r - r'
# root, major?, lead (a letter = a note, '.' holds it, '-' rests: there its echo comes back), bass and drums
B = dict(
 i0=('D2', 0, '- ' * 12, BLADE), i1=('D2', 0, '- ' * 12, '1 r 1 1 r 1 1 r 1 1 r 8'), i2=('D2', 0, '- ' * 12, ROLL), i3=('D2', 0, '- - - - - - - - - A4 . C5', FILL),
 a1=('D2', 0, 'D5 . A4 D5 . E5 F5 . . E5 . C5', ROLL), a2=('A#1', 1, 'D5 . . F5 . . A#5 . . A5 . G5', ROL2), a3=('C2', 1, 'G5 . E5 C5 . E5 G5 . . A5 . G5', ROLL), a4=('D2', 0, 'A5 . . . . . - - - A4 . C5', FILL),
 a4x=('D2', 0, 'A5 . . . . . - - - A4 . C5', 'K h 1 S 1 1 X . . . T L'),
 b1=('A#1', 1, 'A#4 . D5 F5 . . G5 . F5 D5 . .', ROLL), b2=('F2', 1, 'C5 . F5 A5 . . G5 . F5 C5 . .', ROL2), b3=('G2', 0, 'D5 . G5 A#5 . . A5 . G5 D5 . G5', ROLL), b4=('A2', 1, 'A5 . . C#5 . E5 A5 . . . . .', FILL),
 h1=('D2', 0, 'D5 - - D5 - - F5 . E5 D5 - -', 'K h 1 S 1 1 X . . . 1 8'), h2=('D#2', 1, 'D#5 - - D#5 - - G5 . F5 D#5 - -', 'X . . . 1 1 K h 1 X . .'),
 t1=('D2', 0, 'D5 - - F5 - - G#5 . G5 F5 . D5', STAB), t2=('A2', 1, 'C#5 . E5 G5 . E5 A5 . G5 E5 . C#5', FILL), b4r=('A2', 1, 'A5 . . C#5 . E5 A5 . . . - -', FILL),
 l1=('D2', 0, 'D5 . A4 D5 . E5 F5 . . E5 . C5', 'K T T T M M L L 1 S 1 8'),
 e1=('A#1', 1, 'A#5 . . A5 . F5 G5 . . F5 . D5', ROL2), e2=('C2', 1, 'E5 . G5 C5 . E5 G5 . . A5 . C6', FILL), e3=('D2', 0, 'D6 . . A5 . . D5 . . . . .', 'K . 1 K . 1 K . . . . .'),
 s1=('D2', 0, 'A4 . . . . . F4 . . E4 . .', '1 . . - - - 1 . . - - -'), s2=('D2', 0, 'D4 . . . . . - - - - - -', SOFT), s3=('A#1', 1, 'A#4 . . A4 . . F4 . . D4 . .', HALF), s4=('A1', 1, 'E4 . . . . . C#4 . . E4 . .', HALF),
 s5=('G2', 0, 'A#4 . . D5 . . G4 . . A#4 . .', HALF), s6=('D#2', 1, 'D#5 . . D5 . . A#4 . . . . .', STAB), s7=('D2', 0, 'D4 - - D4 - - F4 . E4 D4 - -', STAB), s8=('D#2', 1, 'D#4 - - D#4 - - G4 . F4 D#4 - -', STAB),
 c1=('D2', 0, 'D5 . . F5 . . A5 . . G5 . F5', 'X . . X . . X . . L 1 8'), c2=('A#1', 1, 'D5 . F5 A#5 . . A5 . F5 D5 . .', ROL2), c3=('G2', 0, 'G5 . . F5 . . D5 . . A#4 . .', HALF), c4=('A2', 1, 'C#5 . E5 A5 . . . . . - - -', 'K h 1 S 1 1 T M L - - -'),
 d1=('F2', 1, 'A4 . . C5 . . F5 . . E5 . .', SOFT), d2=('A#1', 1, 'D5 . . C5 . . A#4 . . . . .', SOFT), d3=('D#2', 1, 'D#4 - - D#4 - - G4 . F4 D#4 - -', STAB), d4=('D2', 0, 'D4 . G#4 . . . A4 . . - - -', 'K . 1 K . 1 L . . - - -'),
 j1=('A#1', 1, 'A#4 D5 F5 A#5 . . A5 . G5 F5 . .', ROLL), j2=('C2', 1, 'G5 . E5 G5 . . A5 . . . . .', 'K h 1 S 1 1 T T M M L L'), j3=('D2', 1, 'D6 . . . . . . . . . . .', 'K . . . . . . . . . . .'))
SONGS = dict(open=('i0 i1 i2 i3 a1 a2 a3 a4x b1 b2 b3 b4 h1 h2 t1 t2 b1 b4r l1 a2 a3 a4 e1 e2 e3'.split(), 25 * BAR), story=('s1 s2 s3 s4 s5 s6 s7 s8 s5 s4 t1 t2 a1 a2 a3 e2'.split(), 16 * BAR),
             won=('j1 j2 j3'.split(), 3 * BAR - 18), strait=('c1 c2 c3 c4'.split(), 4 * BAR - 12), foundry=('d1 d2 d3 d4'.split(), 4 * BAR - 12))
def render(name, t, cues=(), slim=0):
    """the speaker's level (-1, 0, 1) at the times t, s.  cues: (picture, sound, number) from tools/scan.py, on voice A where the lead rests"""
    V = dict(A=np.zeros(len(t)), B=np.zeros(len(t))); used = dict(A=np.zeros(len(t), bool), B=np.zeros(len(t), bool)); bars, n = SONGS[name]; end = n * PIC
    def take(v, t0, d, what):
        i, j = np.searchsorted(t, (t0 + 1e-6, min(t0 + d, end))); assert not used[v][i:j].any(), '%s at %.2f s cuts into something (%s)' % (what, t0, name); used[v][i:j] = True; return slice(i, j), t[i:j] - t0
    def phase(f, d, q): g = np.linspace(0, d, 1 + int(d * 2000)); y = f(g); return np.interp(q, g, np.r_[0, np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(g))])
    def lead(t0, d, f, was):
        c, q = take('A', t0, d, 'lead')
        if not len(q): return
        glide = lambda g: f * (1 + ((was / f - 1) * np.exp(-g / .014) if was else 0)) * (1 + .006 * np.sin(2 * np.pi * 5.6 * (g - .24)) * np.clip((g - .24) / .15, 0, 1)); ph = phase(glide, d, q) if was or d > .3 else q * f
        w = (.10 + .32 * np.clip(q / .055, 0, 1)) * (1 - .45 * np.clip((q - .1) / .6, 0, 1)) * np.clip((d - q) / .03, .25, 1); w = np.where(np.floor(ph) % 2 < 1, w, w * .62) * (slim or 1); V['A'][c] = np.where(ph % 1 < w, .5, -.5)
    def thin(v, t0, d, f, w, what): w *= slim or 1; c, q = take(v, t0, d, what); V[v][c] = np.where(q * f % 1 < w * np.clip((d - q) / (d * .7), .2, 1), .5, -.5)
    def bass(t0, d, f, hit):
        c, q = take('B', t0, d, 'bass')
        ph = phase(lambda g: f + 150 * np.exp(-g / .012), d, q) if hit else q * f; x = ph % 1; r = 1.6 + 3.2 * np.exp(-q / .075); w = (.46 - .16 * np.clip(q / .3, 0, 1)) * (min(1, slim * 1.15) if slim else 1); V['B'][c] = np.where((x * r % 1 < .5) & (x < np.maximum(w, 1.02 / r)), .5, -.5)          # a faster pulse, started afresh each turn
    def tom(t0, d, f): c, q = take('B', t0, d, 'tom'); V['B'][c] = np.where(phase(lambda g: f * (.42 + .58 * np.exp(-g / .045)), d, q) % 1 < (.5 - .25 * q / d) * (slim or 1), .5, -.5)
    def hiss(t0, d, c0, c1, thin_, what): c, q = take('B', t0, d, what); k = c0 * d / np.log(c0 / c1) * (1 - (c1 / c0) ** (q / d)); V['B'][c] = np.where(k % 1 < np.clip(1 - thin_ * q / d, .12, 1) * (slim or 1), rnd(np.floor(k) + int(t0 * 1000) * 977), -.5)
    was = None; old = {}
    for b, nm in enumerate(bars):
        root, major, l, low = B[nm]; r = midi(root); l, low = l.split(), low.split(); assert len(l) == len(low) == 12, nm; T0 = b * 12 * ST
        for s in range(12):
            u = T0 + s * ST; k = 1
            while s + k < 12 and l[s + k] == '.': k += 1
            if u >= end: break
            if l[s] not in '.-': f = snap(hz(midi(l[s]))); lead(u, k * ST, f, was); was = f; old.update({b * 12 + s + i: f for i in range(k)})
            elif l[s] == '-':
                was = None; f = old.get(b * 12 + s - 3)
                if f and not any(abs(p * PIC - u) < ST * .99 for p, *_ in cues): thin('A', u, ST * .8, f, .13, 'echo')
            k = 1; c = low[s]
            while s + k < 12 and low[s + k] == '.': k += 1
            if c in '158K': bass(u, min(k * ST * .94, .5), snap(hz(r + 12 + {'1': 0, 'K': 0, '5': 7, '8': 12}[c])), c == 'K')
            elif c in 'TML': tom(u, ST * .9, dict(T=330, M=245, L=180)[c])
            elif c == 'S': hiss(u, .105, 5600, 4200, .12, 'snare')
            elif c == 'h': hiss(u, .012, 9000, 8000, 0, 'tick')
            elif c == 'r': hiss(u, .05, 1500, 500, .3, 'blades')
            elif c == 'X': hiss(u, min(k * ST * .95, .5), 5000, 260, .75, 'blast')
    for p, what, x in cues:
        if what == 'type': thin('A', p * PIC, .05, snap(x), .2, 'blip')
        elif what == 'ping': thin('A', p * PIC, ST * .95, snap(x), .42, 'ping')
    if slim: return V['A'] > 0, V['B'] > 0
    a, b_ = V['A'], V['B']; y = np.where((a == 0) & (b_ != 0), .5, a) + np.where((b_ == 0) & (a != 0), .5, b_); y[(t < .03) | (t > end - .08)] = 0; return y.astype(np.int8)
# ------------------------------------------------------------------------------------------------ is it shrill?  Measured to 16 kHz, unfiltered, as the ear weighs it
def aw(f): f2 = np.maximum(f, 1) ** 2; return 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.259 * (f < 16000)
def wave_of(y, t, end, R=124800): e = np.append(t, end); c = np.r_[0, np.cumsum(y * np.diff(e))]; return np.diff(np.interp(np.arange(int(end * R) + 1) / R, np.r_[0, e[:-1], end] if e[0] > 0 else e, np.r_[0, c] if e[0] > 0 else c)) * R
def edge(x, R=124800, sec=2., at=4000):
    """what lies over 4 kHz against the rest, dB, for every 2 s"""
    n = int(sec * R); f = np.fft.rfftfreq(n, 1 / R); w = aw(f) ** 2; r = []
    for i in range(0, len(x) - n + 1, n):
        q = x[i:i + n]; e = abs(np.fft.rfft((q - q.mean()) * np.hanning(n))) ** 2 * w
        if q.std() > .1 * np.std(x): r.append(10 * np.log10(e[f >= at].sum() / e[f < at].sum()))
    return np.array(r)
def check(name, y, t):
    import wave; end = SONGS[name][1] * PIC; x = wave_of(y.astype(float), t, end); e = edge(x); w = wave.open('build/mus_%s.wav' % name, 'wb'); w.setparams((1, 2, 41600, 0, 'NONE', '')); z = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1); w.writeframes((z * 14000).astype('<i2').tobytes()); w.close()
    print('music %-5s %4.1f s; over 4 kHz against the rest: %.1f dB, worst 2 s %.1f' % (name, end, np.median(e), e.max()), flush=True); assert np.median(e) < -10 and e.max() < -7, 'it would sound shrill'
SLIM = .5; HZ = 200000; CK = 3546894.
def tape(name, T, gap, cues=()):
    """the same music for the cassette socket, which knows low and high only -> 0 or 1 at each look (T, in clocks; gap = how long it lasts).
    Rest is low and stays low: a rest made of lows and highs by turns buzzes with the player's uneven looks, 25 times a second (the user heard it on a real VZ300).
    Both voices' pulses, made narrower, go on the one wire: none is lost, one that would fall on another waits for it"""
    end = T[-1] + gap[-1]; d = np.arange(int(end / CK * HZ)) / HZ; p = []
    for h in render(name, d, cues, SLIM): h[(d < .03) | (d > SONGS[name][1] * PIC - .08)] = False; e = np.diff(np.r_[0, h.astype(np.int8), 0]); p.append(np.stack([np.where(e > 0)[0], np.where(e < 0)[0]], 1) / HZ * CK)
    p = np.concatenate(p); p = p[np.argsort(p[:, 0], kind='stable')]; at = np.append(T, end).astype(float); out = np.zeros(len(T), np.uint8); free = owe = 0.; last = 0
    for s, e in p:
        s2 = max(s, free); free = s2 + e - s; i = int(np.searchsorted(at, s2)); i -= i > 0 and (i == len(at) or at[i] - s2 >= s2 - at[i - 1]); i = max(i, last); want = e - s + owe; j = i + 1
        if i >= len(T): break
        if want < gap[i] * .5: owe = want; continue
        while j < len(T) and at[j] - at[i] + gap[j] * .5 < want: j += 1
        out[i:j] = 1; owe = max(-300, min(300, want - (at[j] - at[i]))); last = j           # what a pulse gains or loses in length at the looks, the next ones give back
    return out
def locked(name, y, T, filt):
    """the buzz: what comes again with every picture whatever the tune does, dB of the music"""
    m = 4974; r = m / PIC; n = SONGS[name][1]; x = wave_of(y.astype(float), T / CK, n * PIC, r); x = x[:len(x) // m * m].reshape(-1, m); X = np.fft.rfft(x, axis=1); f = np.fft.rfftfreq(m, 1 / r); w = aw(f) ** 2 / (1 + (f / 2950) ** 2 * filt) * (f > 20); q = (abs(X) ** 2).mean(0); return 10 * np.log10((np.maximum(abs(X.mean(0)) ** 2 - q / len(x), 0) * w).sum() / (q * w).sum())
def check_tape(name, y, t):
    """the same behind the VZ300's cassette socket: 10K, 470 ohms, 0.12 uF"""
    end = SONGS[name][1] * PIC; x = wave_of(y.astype(float), t, end); n = len(x); m = 1 << int(np.ceil(np.log2(n))); x = np.fft.irfft(np.fft.rfft(x - x.mean(), m) / (1 + 1j * np.fft.rfftfreq(m, 1 / 124800) / 2950), m)[:n]; e = edge(x); print('      on the cassette socket: %.1f dB, worst %.1f' % (np.median(e), e.max()), flush=True); assert np.median(e) < -10 and e.max() < -7, 'it would sound shrill from the socket'
if __name__ == '__main__':
    try: import scan; C = scan.CUES
    except ImportError: C = {}
    for n in SONGS: t = np.arange(int(SONGS[n][1] * PIC * FS)) / FS; check(n, render(n, t, C.get(n, ())), t)
