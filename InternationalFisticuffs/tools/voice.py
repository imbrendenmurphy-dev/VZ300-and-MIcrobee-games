#!/usr/bin/env python3
"""The announcer and the country themes -> build/media/*.vox and voices.txt  (played by src/voice.asm)

The speech is Windows' own voice (George), dropped in pitch and squeezed hard.  The themes are ours, written for the
speaker: two voices of +-1/2.  Both are then made into the 27 levels of tools/voiceplay.py.  build/media/voices.wav has them all in a row.
"""
import math, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speaker, voiceplay
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'build', 'media'); SAY = os.path.join(HERE, 'build', 'cache', 'say')
SLOT = 160; OVER = 8
DT = SLOT / OVER / speaker.CLOCK; FS = 1 / DT                    # everything is made at 8 times the player's rate
LOWCUT = 400; PITCH = .10; PRES = .6; COMP = .3; TIGHT = 700; LOOK = .004
DRIVE = 1.7                                                      # how hard the limiter is pushed: louder, and less clear
rng = np.random.default_rng(5)

SPEECH = {   # name: (words, rate, pitch)
 'R1': ('Round one!', 0, .84), 'R2': ('Round two!', 0, .84), 'RF': ('Final round!', 0, .84), 'FIGHT': ('Fight!', 0, .82),
 'KO': ('K, O!', 1, .8), 'PERFECT': ('Perfect!', -1, .82), 'TIME': ('Time up!', 0, .84), 'FINISH': ('Finish it!', 0, .8),
 'DRAW': ('Draw game.', 0, .84), 'WIN': ('You win!', -1, .84), 'LOSE': ('You lose.', -2, .8), 'WINS': ('wins!', -1, .84),
 'CHOOSE': ('Choose your fighter!', 1, .86), 'VS': ('versus', 1, .86), 'CHAMP': ('The new champion of the world!', 0, .84),
 'N0': ('Flick!', 0, .84), 'N1': ('Dusty!', 0, .84), 'N2': ('Neekoss!', 0, .84), 'N3': ('Hahna!', 0, .84), 'N4': ('Ahmoon!', 0, .84),
 'N5': ('Sigroon!', 0, .84), 'N6': ('Loopay!', 0, .84), 'N7': ('Rahvee!', 0, .84), 'N8': ('Maxwell Sable!', 0, .8),
 'TITLE': ('International Fisticuffs!', 0, .84),
}


def said(name):
    t, r, p = SPEECH[name]
    return os.path.join(SAY, 'George_%s_%d.wav' % (''.join(c for c in t if c.isalnum()), r))


def speak_all():
    """have Windows' George say whatever is not said yet, in one go"""
    os.makedirs(SAY, exist_ok=True)
    todo = ["Say '%s' '%s' %.2f" % (said(k), t, 1 + r * .12) for k, (t, r, p) in SPEECH.items() if not os.path.exists(said(k))]
    if not todo: return
    ps = """$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
[void][Windows.Storage.Streams.DataReader,Windows.Storage.Streams,ContentType=WindowsRuntime]
$m=([System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($o,$t){ $k=$m.MakeGenericMethod($t).Invoke($null,@($o)); [void]$k.Wait(-1); $k.Result }
$s=New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$s.Voice=[Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | ? { $_.DisplayName -like '*George*' } | select -First 1
function Say($f,$t,$r){ $s.Options.SpeakingRate=$r
 $w=Await ($s.SynthesizeTextToStreamAsync($t)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
 $d=New-Object Windows.Storage.Streams.DataReader($w.GetInputStreamAt(0)); [void](Await ($d.LoadAsync([uint32]$w.Size)) ([uint32]))
 $b=New-Object byte[] $w.Size; $d.ReadBytes($b); [IO.File]::WriteAllBytes($f,$b) }
""" + '\n'.join(todo)
    subprocess.check_call(['powershell', '-NoProfile', '-Command', ps])


def filt(x, fs, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / fs) + 1e-6; g = np.ones(len(f))
    if lo: g *= 1 / (1 + (lo / f) ** 4) ** .5
    if hi: g *= 1 / (1 + (f / hi) ** 8) ** .5
    return np.fft.irfft(X * g, len(x))


def speech(name):
    t, r, p = SPEECH[name]
    w = wave.open(said(name)); rate = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.
    k = np.nonzero(np.abs(x) > .012)[0]; x = x[max(0, k[0] - 150):k[-1] + 700]
    x = np.concatenate([x, np.zeros(int(rate * .05))])
    fs = rate * (p + PITCH)                                        # a shade deeper (more, or an echo, and nobody can follow it)
    up = 4; X = np.fft.rfft(x); x = np.fft.irfft(X, len(x) * up) * up; fs *= up     # (no false highs from the steps)
    x = filt(x, fs, LOWCUT, 7000); x = x + PRES * filt(x, fs, 1300, 5000)                 # what a small speaker plays loudest
    h = np.hanning(TIGHT * up); e = np.sqrt(np.maximum(0, np.convolve(x * x, h / h.sum(), 'same')))
    gate = np.clip((e / e.max() - .012) / .02, 0, 1)                                 # silence is silence
    x = gate * x / (e + .12 * e.max()) ** COMP
    x = filt(x, fs, None, 7000); x = x / np.percentile(abs(x), 99.5)
    k = int(LOOK * fs); a = np.abs(x); q = len(a) // k + 1; pk = np.pad(a, (0, q * k - len(a))).reshape(q, k).max(1)
    pk = np.maximum(pk, np.maximum(np.append(pk[1:], 0), np.append(0, pk[:-1])))      # a limiter: the loud moments are turned
    g = np.interp(np.arange(len(x)), (np.arange(q) + .5) * k, 1 / np.maximum(1, DRIVE * pk))   # down smoothly, never clipped
    x = np.clip(x * DRIVE * g, -1, 1)
    n = int(len(x) / fs / DT); x = np.interp(np.arange(n) * DT * fs, np.arange(len(x)), x)
    r_ = int(.02 / DT); x[-r_:] *= np.linspace(1, 0, r_)
    return x * .97


# ---------------------------------------------------------------- themes for two voices
def hz(n):
    k = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}[n[0]]; i = 1
    if n[i] in '#b': k += 1 if n[i] == '#' else -1; i += 1
    return 440. * 2 ** ((k + 12 * (int(n[i:]) - 4)) / 12)


class Two:
    """two voices of +-1/2; loudness is the width of the pulse"""
    def __init__(s, dur): s.n = int(dur / DT); s.v = [np.zeros(s.n), np.zeros(s.n)]
    def sl(s, t, d): i = int(t / DT); return slice(i, max(i, min(s.n, i + int(d / DT))))
    def tone(s, v, t, d, note, kind='pluck', vib=0., bend=0.):
        q = s.sl(t, d); k = q.stop - q.start
        if k <= 0: return
        tt = np.arange(k) * DT; f = (hz(note) if isinstance(note, str) else note) * (1 + vib * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt / .15, 0, 1))
        f = f * 2 ** (bend * np.exp(-tt / .03) / 12); p = np.cumsum(f) * DT % 1.
        duty = {'pluck': .06 + .44 * np.exp(-tt / .10), 'hold': np.full(k, .40), 'brass': .18 + .32 * np.minimum(1, tt / .05), 'thin': np.full(k, .14),
                'bass': .20 + .30 * np.exp(-tt / .15), 'bell': .04 + .30 * np.exp(-tt / .25)}[kind]
        duty = duty * np.clip((d - tt) / .012, 0, 1); s.v[v][q] = np.where(p < duty, .5, -.5)
    def noise(s, v, t, d, hold=3):
        hold = round(hold * 113 / (SLOT / OVER))
        q = s.sl(t, d); k = q.stop - q.start; s.v[v][q] = np.repeat(np.where(rng.random(k // hold + 1) < .5, .5, -.5), hold)[:k]
    def drum(s, v, t, f0=160, f1=50, d=.09):
        q = s.sl(t, d); tt = np.arange(q.stop - q.start) * DT; p = np.cumsum(f1 + (f0 - f1) * np.exp(-tt / .025)) * DT % 1
        s.v[v][q] = np.where(p < .5, .5, -.5)
    def seq(s, v, t, beat, notes, kind='pluck', gap=.9, **k):
        for nn, ln in notes:
            if nn: s.tone(v, t, ln * beat * gap, nn, kind, **k)
            t += ln * beat
        return t
    def out(s):
        a, b = s.v; a = np.where((a == 0) & (b != 0), .5, a); b = np.where((b == 0) & (a != 0), .5, b)
        x = a + b; e = int(.03 / DT); x[-e:] = 0
        return x


def australia():
    """a didgeridoo with clapsticks, and a high-lonesome phrase"""
    T = Two(3.0); b = .2
    q = T.sl(0, 2.9); tt = np.arange(q.stop - q.start) * DT
    p = np.cumsum(66 * (1 + .04 * np.sin(2 * np.pi * 5 * tt))) * DT % 1
    T.v[1][q] = np.where(p < .18 + .30 * np.abs(np.sin(2 * np.pi * 2.5 * tt)), .5, -.5)
    for k in (0, 2, 3, 4, 6, 8, 10, 11, 12): T.noise(0, k * b, .02, 1); T.tone(0, k * b + .02, .03, 1900., 'hold')
    T.seq(0, 7 * b + .06, b, [('D4', 1), ('F4', 1), ('A4', 1.5), ('G4', .5), ('D4', 3)], 'hold', vib=.012)
    return T.out()


def usa():
    """a twanging saloon-and-spurs riff"""
    T = Two(2.7); b = .15
    T.seq(0, 0, b, [('E3', 1), ('G3', 1), ('A3', 1), ('A#3', 1), ('B3', 2), ('D4', 1), ('E4', 3), ('D4', 1), ('B3', 1), ('G3', 1), ('E3', 4)], bend=-1.)
    for k in range(0, 14, 2): T.tone(1, k * b, b * .8, 'E2' if k % 4 == 0 else 'B2', 'bass')
    for k in range(1, 14, 2): T.noise(1, k * b, .03)
    T.tone(1, 14 * b, .5, 'E2', 'bass'); return T.out()


def greece():
    """a bouzouki picking up speed"""
    T = Two(2.9); t = 0; b = .19
    for nn in ('D5', 'C#5', 'D5', 'F5', 'E5', 'D5', 'C#5', 'A4', 'Bb4', 'C#5', 'D5', 'E5', 'C#5', 'D5'):
        for r in range(2): T.tone(0, t + r * b / 2, b / 2 * .9, nn)
        t += b; b *= .965
    T.tone(0, t, .6, 'D5'); u = 0; b = .19
    for k in range(14):
        if k % 2 == 0: T.tone(1, u, b * .7, 'D3' if k % 4 == 0 else 'A2', 'bass')
        else: T.noise(1, u, .02, 1)
        u += b; b *= .965
    T.tone(1, u, .6, 'D2', 'bass'); return T.out()


def japan():
    """koto and a big drum"""
    T = Two(3.0)
    for t in (0, .36, .54, 1.44, 2.1, 2.28): T.drum(1, t, 190, 62, .14)
    T.seq(0, .02, .18, [('A5', 1), ('F5', .5), ('E5', 1.5), ('C5', 1), ('B4', 1), ('A4', 2), ('E4', .5), ('A4', .5), ('B4', 1), ('C5', 1), ('E5', 1), ('E5', 4)], 'bell', gap=.98, bend=.7)
    return T.out()


def egypt():
    """the snake wakes: a reed over a drone"""
    T = Two(3.0)
    q = T.sl(0, 2.9); tt = np.arange(q.stop - q.start) * DT; p = 73.4 * tt % 1; T.v[1][q] = np.where(p < .16, .5, -.5)
    for t, d in ((0, .1), (.28, .05), (.42, .05), (.56, .1), (.84, .05), (1.12, .1), (1.4, .05), (1.54, .05), (1.68, .1), (1.96, .05), (2.24, .1)): T.drum(1, t, 260, 90, d)
    T.seq(0, .04, .14, [('D4', 2), ('Eb4', 1), ('F#4', 1), ('G4', 2), ('F#4', 1), ('Eb4', 1), ('F#4', 1), ('G4', .5), ('F#4', .5), ('Eb4', 2), ('C4', 1), ('D4', 6)], 'hold', gap=.97, vib=.014, bend=-.8)
    return T.out()


def iceland():
    """horns over the water"""
    T = Two(3.0); b = .23
    T.seq(0, 0, b, [('A3', 1.5), ('E4', .5), ('A4', 2), ('G4', 1), ('E4', 1), ('B4', 2), ('A4', 4)], 'brass', gap=.96)
    T.seq(1, 0, b, [('A2', 1.5), ('A2', .5), ('A2', 2), ('G2', 2), ('E2', 2), ('A2', 4)], 'brass', gap=.96)
    for t in (0, 4 * b, 8 * b): T.drum(1, t, 170, 45, .15)
    return T.out()


def mexico():
    """two trumpets in thirds"""
    T = Two(2.8); b = .135
    A = [('G4', 1), ('C5', 1), ('E5', 1), ('G5', 2), ('E5', 1), ('F5', 1), ('E5', 1), ('D5', 1), ('E5', 2), ('C5', 1), ('D5', 1), ('B4', 1), ('G4', 1), ('C5', 4)]
    B = [('E4', 1), ('G4', 1), ('C5', 1), ('E5', 2), ('C5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('C5', 2), ('G4', 1), ('F4', 1), ('D4', 1), ('F4', 1), ('E4', 4)]
    T.seq(0, 0, b, A, 'brass', gap=.85, vib=.01); T.seq(1, 0, b, B, 'brass', gap=.85); return T.out()


def india():
    """a sitar sliding over its drone, and tabla"""
    T = Two(3.0); b = .145
    for k in range(20):
        T.tone(1, k * b, b, 'C3' if k % 4 else 'G2', 'pluck')
        if k in (0, 3, 6, 8, 11, 14, 16): T.drum(1, k * b, 320, 110, .07)
    T.seq(0, 0, b, [('C4', 1), ('E4', 1), ('F4', 1), ('G4', 2), ('Ab4', 1), ('G4', 1), ('B4', 2), ('C5', 2), ('B4', .5), ('Ab4', .5), ('G4', 1), ('F4', 1), ('E4', 1), ('Db4', 1), ('C4', 4)], 'pluck', gap=1., bend=-1.6)
    return T.out()


def circus():
    """the ringmaster's gallop, slightly wrong"""
    T = Two(3.0); b = .105
    m = ['G5', 'F#5', 'F5', 'F#5', 'F5', 'E5', 'Eb5', 'E5', 'Eb5', 'D5', 'C#5', 'D5', 'C#5', 'C5', 'B4', 'C5', 'Eb5', 'G5', 'B4', 'D5', 'F5', 'G#4', 'B4', 'D5']
    T.seq(0, 0, b, [(n, 1) for n in m] + [('C5', 1), (None, 1), ('C4', 2)], 'pluck')
    for k in range(0, 24, 2): T.tone(1, k * b, b * .9, ('C3', 'G2')[k // 4 % 2] if k % 4 == 0 else 'Eb4', 'bass')
    T.tone(1, 24 * b, b, 'C3', 'bass'); T.tone(1, 26 * b, 2 * b, 'C2', 'bass'); return T.out()


THEMES = dict(zip(['T%d' % i for i in range(9)], [australia, usa, greece, japan, egypt, iceland, mexico, india, circus]))


def main():
    os.makedirs(OUT, exist_ok=True); speak_all()
    names = list(SPEECH) + list(THEMES)
    src = [speech(n) for n in SPEECH] + [THEMES[n]() for n in THEMES]
    src = [x[:len(x) // OVER * OVER].reshape(-1, OVER).mean(1) for x in src]
    from concurrent.futures import ProcessPoolExecutor
    by = sorted(range(len(src)), key=lambda i: -len(src[i])); lots = [by[k:k + 9] for k in range(0, len(by), 9)]; lv = [None] * len(src)
    with ProcessPoolExecutor(4) as ex:                   # (clips of about one length together)
        for lot, r in zip(lots, ex.map(speaker.encode27, [[src[i] for i in l] for l in lots])):
            for i, y in zip(lot, r): lv[i] = y
    voiceplay.build(os.path.join(OUT, 'VPLAY.BIN'))
    wav = []
    for n, l in zip(names, lv):
        d = bytes(l); d += b'\x0d' * (-len(d) % 512 + 512)       # (the last sector is read, not played)
        assert len(d) // 512 < 256, n
        open(os.path.join(OUT, n + '.vox'), 'wb').write(d)
        wav += [speaker.play27(l, OVER), np.zeros(int(.35 / DT))]
    open(os.path.join(OUT, 'voices.txt'), 'w').write(' '.join(names))
    x = np.concatenate(wav); x = filt(x, FS, 90, 6000); x = np.clip(x * .6, -1, 1)
    x = x[::4]; w = wave.open(os.path.join(OUT, 'voices.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(round(FS / 4)))
    w.writeframes((x * 32000).astype('<i2').tobytes()); w.close()
    print('%d clips, %.1f s, %.2f MB' % (len(names), sum(map(len, lv)) * DT * OVER, sum(map(len, lv)) / 1e6))
    print(' '.join('%s %.2f' % (n, len(l) * DT * OVER) for n, l in zip(names, lv)))


if __name__ == '__main__':
    main()
