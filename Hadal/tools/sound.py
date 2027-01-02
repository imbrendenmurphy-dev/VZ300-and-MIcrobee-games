"""The sound of the films (title, stories, pieces of the game, log, opening, end), streamed off the card with the pictures (song.py is the music).
1,024 looks a picture of three fields, 17,129 a second, each look two pulses, a third and two thirds of it: four steps, evenly spaced.  Nothing is rounded to them, so there
is no hiss, and the speaker and the cassette socket play the same.  `edge` stops the build if it is shrill.
py tools/sound.py [STRIP or film] -> build/snd_*.wav, and how shrill it is, to 16 kHz"""
import numpy as np, os, sys, wave, zlib
import song as M, outs
FS, P, WPER = M.FS, M.P, M.WPER; LEAD = 3; ROWS = 56                                       # LEAD: the sound is so many pictures ahead of its picture on the card
def aw(f): f2 = np.maximum(f, 1) ** 2; return 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.259 * (f < 16000)
def edge(y, fs, sec=2., at=4000):
    """for every 2 s: what is above 4 kHz (to 16 kHz) against what is below, A-weighted, dB.  Never measure below 5 kHz only"""
    n = int(sec * fs); f = np.fft.rfftfreq(n, 1 / fs); w = aw(f) ** 2; r = []
    for i in range(0, len(y) - n + 1, n):
        x = y[i:i + n]; e = abs(np.fft.rfft((x - x.mean()) * np.hanning(n))) ** 2 * w
        if x.std() > .1 * np.std(y): r.append(10 * np.log10(e[f >= at].sum() / e[f < at].sum()))
    return np.array(r)
# ------------------------------------------------------------------------------------------------ strips of films
def cues(c, n):
    """what is heard besides the music: the effects of the pieces of the game, and of how it is played.  (picture of 40 ms, effect)"""
    import cine; names = 'SHOT HIT GONE HURT BOOM SPIT SNAP WARN START GLANCE BEAT POD PING BHIT'.split()
    if c[:4] == 'demo' and cine.DEMO is not None: return [(t, names[int(v) - 1]) for t, v in enumerate(cine.DEMO['sfx' + c[4:]][:n]) if v]
    if c == 'howto': dead = [30 + 25 * q for q in range(5)]; return [(200 + t, 'GONE' if t in dead else 'SHOT') for t in range(4, 142) if t in dead or t % 7 == 0] + [(414, 'PING'), (420, 'GONE'), (426, 'GONE'), (434, 'GONE')] + [(492 + t, 'BHIT') for t in range(8, 148, 18)] + [(26 + 34 * q, 'POD') for q in range(4)]
    return []
STORY = ['gone%d' % m for m in range(1, 7)] + ['cont', 'over', 'all']
def STRIPS():
    """name, films (film, its sound, pictures of 40 ms, is the log written on it, what the panel says), does it go round"""
    import cine; L = dict(cine.CLIPS); return [('ATTR', [(c, c, L[c], f, w) for c, f, w in cine.SHOWS], True), ('OPEN', [('open', 'open', L['open'], 0, 0)], False), ('END', [('end', 'end', L['end'], 0, 0)], False), ('NAME', [('log', 'name', L['log'], 1, 0)], True)] + [(c.upper(), [(c, 'test', L[c], 0, 0)], True) for c in ('spk', 'tap', 'duo')] + [(c.upper(), [(c, c, L[c], 0, 0)], False) for c in STORY]
def mix(films, round_):
    """films: (film, sound, pictures of 40 ms).  -> 0 to 3 (0 is rest), 1,024 looks for every picture of 60 ms"""
    import wide; seen = {}; out = []
    for c, s, n, *_ in films: out.append(M.piece(s, n, seen.get(s, 0), cues(c, n), wide.N[c] * WPER)); seen[s] = seen.get(s, 0) + 1
    y = np.concatenate(out)
    if not round_: y[-LEAD * WPER:] = 0
    return y
SPEAKER = np.array([(-1, -1), (-1, 0), (1, 0), (1, 1)]); SOCKET = np.array([(0, 0), (1, 0), (0, 1), (1, 1)])      # the two pulses for the four steps, even ones for both outputs: if they
# are not, every two notes grind against each other (until 0.15 the speaker's were 3 : 2 : 1, and that was only 12 dB under the music)
def played(y, book=SPEAKER):                                                               # if the second voice adds less than the first, as until 0.15, each two notes grind against each other (12 dB under the music; now 20 to 30). All four even is too sharp (17 kHz and what lies round it)
    """what is heard, nine values a look"""
    return np.repeat(book[np.asarray(y)].reshape(-1), np.tile([3, 6], len(y))).astype(float)
def taped(x, fs):
    """what is left of it behind the VZ300's socket: 10K, 470 ohms, 0.12 uF"""
    F = np.fft.rfft(x); return np.fft.irfft(F / (1 + 1j * np.fft.rfftfreq(len(x), 1 / fs) / 2950), len(x))
def make(nm, films, round_, check=True):
    """-> 0 to 3 for every look, kept from one build to the next"""
    import wide; key = '%08x' % zlib.crc32(repr((films, round_, [wide.N[q[0]] for q in films])).encode() + b''.join(open('tools/' + f, 'rb').read() for f in ('song.py', 'demo.npz', 'sound.py'))); f = 'build/snd_%s.npz' % nm
    if os.path.exists(f):
        z = np.load(f)
        if str(z['key']) == key: return z['cod']
    y = mix(films, round_); e = []; et = []; fs = FS * 9; w = wave.open('build/snd_%s.wav' % nm, 'w'); w.setparams((1, 2, 51387, 0, 'NONE', ''))
    for i in range(0, len(y), 40 * 17129): x = played(y[i:i + 40 * 17129]); e = np.append(e, edge(x, fs)); et = np.append(et, edge(taped(played(y[i:i + 40 * 17129], SOCKET), fs), fs)); w.writeframes((x.reshape(-1, 3).mean(1) * 20000).astype(np.int16).tobytes())
    w.close(); print('sound %-8s %4.0f s; sharp (over 4 kHz) against the rest, as the ear weighs it: speaker %.1f dB, worst 2 s %.1f; cassette %.1f, worst %.1f' % (nm, len(y) / FS, np.median(e), e.max(), np.median(et), et.max()), flush=True)
    assert not check or np.median(e) < -10 and e.max() < -7, 'the films would sound shrill: see the top of tools/sound.py'
    np.savez_compressed(f, cod=y, key=key); return y
def tables(out):
    """a unit with the tables for an output (0 the speaker, 1 the cassette socket, 2 both): byte -> latch, for each of its four looks the two pulses"""
    b = np.arange(256); sp = np.array([0x28, 8, 9])[SPEAKER + 1] if out != 1 else np.full((4, 2), 8); lv = sp | (SOCKET * 6 if out else 0); return b''.join(lv[b >> 2 * k & 3, j].astype(np.uint8).tobytes() for k in range(4) for j in range(2))
def units(nm, films, round_, img, css):
    """pictures and 256 bytes of sound: that of the picture LEAD further on.  A page is gone through four times: byte i holds looks i, i + 256, i + 512, i + 768.
    The lowest bits of byte 0 belong to the picture: colours, log, a new film begins, what the panel says (the player reads them, and then plays byte 1 there too: they are not heard)"""
    import wide; n = len(img); c = make(nm, films, round_).reshape(n, 4, 256); c = np.concatenate([c[LEAD:], c[:LEAD] if round_ else np.zeros((LEAD, 4, 256), np.uint8)]); fl = np.zeros((n, 4), np.uint8); fl[:, 0] = css & 1; p = 0
    for f, _, _, log, w in films: k = wide.N[f]; fl[p:p + k, 1] = log; fl[p, 2] = 1; fl[p, 3] = w; p += k
    assert p == n; c[:, :, 0] = c[:, :, 0] & 2 | fl; b = c[:, 0] | c[:, 1] << 2 | c[:, 2] << 4 | c[:, 3] << 6; return np.concatenate([img.reshape(n, ROWS * 32), b], 1).astype(np.uint8).tobytes()
if __name__ == '__main__':
    import wide
    for nm, films, round_ in STRIPS():
        if len(sys.argv) < 2 or nm in sys.argv[1:]: make(nm, films, round_, False)
    for c in sys.argv[1:]:
        if c in M.PLAY: make('film_' + c, [(c if c in wide.N else 'log', c, dict(wide.C.CLIPS).get(c, 400), 0, 0)], False, False)
