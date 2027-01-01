"""What is heard while we play: short blips on a steady beat, a tune for every kind of place (src/blip.asm plays them; tools/music.py has the long ones, for still pictures).
A tune: fields to a step (50 a second; even), semitones to move it, width of the pulse at first (128 is half: full and round; less is thinner), bend in Hz each 1.3 ms (up: bubbles, drips), its bars in order, the bars themselves
(a note or . for each step), and the drums, one pattern for all bars or a dict (k the drum, h the hat, b both)."""
import re
V = {1: 'E5 . . G5 . . A5 . . . G5 . A5 . . .', 2: 'G5 . . E5 . . D5 . . . E5 . D5 . . .', 3: 'C5 . . D5 . . E5 . . . G5 . E5 . . .', 4: 'D5 . . . D5 E5 D5 . . . . . G4 . . .',
     7: 'C5 . . D5 . . E5 . . . D5 . E5 . . .', 8: 'C5 . . . E5 G5 C6 . . . . . . . . .', 9: 'A5 . A5 . . G5 . A5 . . C6 . . . A5 .', 'a': 'G5 . G5 . . E5 . G5 . . A5 . . . G5 .', 'b': 'G5 . E5 . D5 . . E5 . . D5 . . . . .'}
TUNES = dict(
    # ---- the Green Age: the vale (the lullaby, dancing), the wood, the moor, the marsh, the sleeper's head, the coast
    vale=(6, 0, 110, 6, '1 2 3 4 1 2 7 8 9 a 9 b', V, 'k...h...k.k.h...'),
    wood=(8, 0, 90, 0, '1 2 3 4 1 2 3 4 5 6 7 8', {1: 'A4 . C5 . E5 . . D5 . . C5 . B4 . . .', 2: 'A4 . C5 . E5 . . G5 . . E5 . . . . .', 3: 'A5 . . G5 . . E5 . D5 . C5 . B4 . . .', 4: 'C5 . B4 . A4 . . . . E5 . E5 . . . .',
          5: 'F5 . A5 . . F5 . . E5 . G5 . . E5 . .', 6: 'D5 . F5 . . D5 . . E5 . . . E5 . D5 .', 7: 'C5 . E5 . . C5 . . B4 . D5 . . B4 . .', 8: 'A4 . . . A4 . . . . . E5 . . . . .'}, 'k.....h.k.....h.'),
    moor=(6, 0, 110, 0, '1 2 3 4 1 2 3 4 5 6 7 8 5 6 7 8', {1: 'D5 . E5 F5 . A5 . . A5 G5 . F5', 2: 'E5 . F5 G5 . E5 . . C5 . . .', 3: 'D5 . E5 F5 . A5 . . D6 C6 . A5', 4: 'G5 . E5 F5 . E5 D5 . . . . .',
          5: 'D6 . . C6 . A5 C6 . . A5 . G5', 6: 'F5 . G5 A5 . F5 G5 . . E5 . .', 7: 'F5 . . E5 . D5 E5 . . C5 . A4', 8: 'D5 . F5 E5 . C5 D5 . . . . .'}, 'k..h..k.h...'),
    marsh=(6, 0, 110, 45, '1 2 3 4 5 6 1 2 7 8', {1: 'G4 . . A#4 . . C5 . . A#4 . . G4 . . .', 2: '. . C5 . C#5 . C5 . . A#4 . G4 . . . .', 3: 'G4 . . A#4 . . C5 . . D5 . . F5 . . .', 4: '. . D5 . F5 . D5 . C5 . A#4 . G4 . . .',
          5: 'C5 . . D#5 . . F5 . . D#5 . . C5 . . .', 6: '. . F5 . F#5 . F5 . . D#5 . C5 . . . .', 7: 'D5 . . F5 . . G5 . . F5 . D5 . C5 . .', 8: 'A#4 . G4 . . . . . G4 . G4 . . . . .'}, 'k..h..k..h..k.h.'),
    head=(8, 0, 128, 0, '1 2 3 4 1 2 3 4 5 6 7 8', {1: 'E5 . . . B4 . . . E5 . F#5 . G5 . . .', 2: 'F#5 . . . D5 . . . . . . . B4 . . .', 3: 'E5 . . . B4 . . . G5 . A5 . B5 . . .', 4: 'A5 . . G5 . . F#5 . . . E5 . . . . .',
          5: 'C6 . . B5 . . G5 . . . A5 . B5 . . .', 6: 'A5 . . G5 . . E5 . . . . . . . . .', 7: 'C5 . . E5 . . G5 . . . F#5 . E5 . . .', 8: 'D#5 . . F#5 . . B5 . . . . . B5 . B5 .'}, 'k...h...k..kh...'),
    coast=(6, 0, 110, 6, '1 2 3 4 5 6 7 8', {1: 'E5 . . G5 . . E5 . . . C6 . . . A5 .', 2: 'G5 . . . E5 . G5 . . . . . . . . .', 3: 'F5 . . A5 . . F5 . . . A5 . . . G5 .', 4: 'E5 . . . D5 . E5 . . . . . . . . .',
          5: 'E5 . . G5 . . E5 . . . C6 . . . D6 .', 6: 'E6 . . . D6 . C6 . . . A5 . . . . .', 7: 'A5 . A5 . . C6 . . B5 . B5 . . D6 . .', 8: 'C6 . . . G5 . . E5 . . C5 . . . . .'}, 'k..h..k.h..k..h.'),
    # ---- the Grey Age: the ash (after Beethoven), and by the giant, whose eyes are open
    ash=(8, 0, 80, 0, '1 2 3 4 1 2 3 4 5 6 5 8', {1: 'G#4 C#5 E5 G#4 C#5 E5 G#4 C#5 E5 G#5 . G#5', 2: 'G#5 . . G#4 C#5 E5 G#4 C#5 E5 . . .', 3: 'A4 C#5 E5 A4 C#5 E5 A4 D5 F#5 A5 . G#5', 4: 'G#4 C5 F#5 G#4 C#5 E5 G#4 C#5 D#5 F#4 C5 D#5',
          5: 'E5 . . D#5 . . C#5 . . G#4 . .', 6: 'A4 . . B4 . . C#5 . . . . .', 8: 'D#5 . . C5 . . C#5 . . . . .'}, 'k.....h.....'),
    stare=(6, 0, 128, 0, '1 2 3 4 1 2 3 4 5 6 5 8', {1: 'C5 . . C5 . . D#5 . C5 . . . F#5 . F5 .', 2: 'D#5 . . C5 . . . . . . . . G4 . A#4 .', 3: 'C5 . . C5 . . D#5 . F5 . . . G5 . G#5 .', 4: 'G5 . . F5 . . D#5 . . . D5 . B4 . . .',
          5: 'G5 . F5 . D#5 . . . G#5 . G5 . F5 . . .', 6: 'D#5 . D5 . C5 . . . . . . . C5 . C5 .', 8: 'B4 . D5 . F5 . . . D5 . B4 . G4 . . .'}, 'k..k..h.k..k..h.'),
    # ---- the Crown Age: Greensleeves as a dance, and the castle's march
    fair=(6, 5, 100, 0, '1 2 3 4 1 2 7 8 9 2 3 c 9 2 7 8', {1: 'C5 . . . D5 . E5 . . F5 E5 .', 2: 'D5 . . . B4 . G4 . . A4 B4 .', 3: 'C5 . . . A4 . A4 . . G#4 A4 .', 4: 'B4 . . . G#4 . E4 . . . A4 .', 7: 'C5 . . B4 A4 . G#4 . . F#4 G#4 .', 8: 'A4 . . . . . A4 . . . . .',
          9: 'G5 . . . . . G5 . . F#5 E5 .', 'c': 'B4 . . . G#4 . E4 . . . . .'}, 'k...h.k...h.'),
    march=(6, 0, 110, 0, '1 2 3 4 1 2 3 4 5 6 7 8', {1: 'D5 . D5 D5 . . F#5 . . . A5 . . . . .', 2: 'G5 . G5 F#5 . . E5 . . . A4 . . . . .', 3: 'D5 . D5 D5 . . F#5 . . . D6 . . . . .', 4: 'C#6 . B5 A5 . . G#5 . . . A5 . . . . .',
          5: 'B5 . . A5 . . G5 . B5 . . . A5 . . .', 6: 'A5 . . G5 . . F#5 . A5 . . . G5 . . .', 7: 'G5 . . F#5 . . E5 . G5 . . . F#5 . E5 .', 8: 'D5 . F#5 E5 . . D5 . . . D5 . . . . .'}, 'k.hhk...k.h.k.h.'),
    # ---- the Gone Age: after Satie, and drips among the bones
    empty=(8, 0, 70, 0, '1 2 3 4 1 2 5 6', {1: 'G4 . . B4 . . F#5 . A5 . G5 .', 2: 'F#5 . C#5 . B4 . C#5 . D5 . . .', 3: 'A4 . . D5 . . F#5 . . . . .', 4: 'G4 . . B4 . . F#5 . . . . .', 5: 'A4 . . D5 . . E5 . F#5 . D5 .', 6: 'G4 . . B4 . . D5 . . . . .'}, '......h.....'),
    bones=(8, 0, 60, 60, '1 2 3 4', {1: 'E6 . . . B5 . . . . . F5 . E5 . . .', 2: '. . G5 . . . F5 . . . . . E5 . . .', 3: 'E6 . . . C6 . . . . . B5 . A5 . . .', 4: '. . F5 . . . E5 . . . . . E5 . . .'}, 'k.........k...h.'),
    # ---- indoors: a minuet (Petzold), and in the later ages a lullaby (Brahms); the caves drip
    house=(10, 5, 80, 0, '1 2 3 4 5 6 7 8 1 2 3 4 5 6 f g', {1: 'D5 . G4 A4 B4 C5', 2: 'D5 . G4 . G4 .', 3: 'E5 . C5 D5 E5 F#5', 4: 'G5 . G4 . G4 .', 5: 'C5 . D5 C5 B4 A4', 6: 'B4 . C5 B4 A4 G4', 7: 'F#4 . G4 A4 B4 G4', 8: 'B4 . A4 . . .', 'f': 'A4 . B4 A4 G4 F#4', 'g': 'G4 . . . . .'}, 'k.h.h.'),
    hearth=(12, 0, 80, 0, '0 1 2 3 4 5 6 7 8 9 a b c 9 a d e', {0: '. . . . E5 E5', 1: 'G5 . . . E5 E5', 2: 'G5 . . . E5 G5', 3: 'C6 . B5 . A5 .', 4: 'A5 . G5 . D5 E5', 5: 'F5 . D5 . D5 E5', 6: 'F5 . . . D5 F5', 7: 'B5 A5 G5 . B5 .', 8: 'C6 . . . C5 C5',
          9: 'C6 . . . A5 F5', 'a': 'G5 . . . E5 C5', 'b': 'F5 . G5 . A5 .', 'c': 'G5 . . . C5 C5', 'd': 'F5 . E5 . D5 .', 'e': 'C5 . . . . .'}, '..h.h.'),
    cave=(6, 0, 80, 70, '1 2 3 4 1 2 5 6', {1: 'E5 . . E6 . . B5 . . . E5 . . D6 . .', 2: 'E5 . . B5 . . A5 . G5 . . . . . . .', 3: 'C5 . . C6 . . G5 . . . C5 . . B5 . .', 4: 'D5 . . A5 . . F#5 . B4 . . . . . . .', 5: 'A4 . . A5 . . E5 . . . A4 . . G5 . .', 6: 'B4 . . F#5 . . D#5 . B5 . . . . . . .'}, 'k.....h...k.....'),
    lamp=(6, 0, 80, 40, '1 2 3 4 1 2 3 5', {1: 'A4 . . E5 . . A5 . G#5 . . . E5 . . .', 2: 'F5 . . E5 . . D5 . . . . . E5 . . .', 3: 'A4 . . E5 . . B5 . C6 . . . G#5 . . .', 4: 'A5 . . F5 . . E5 . . . . . . . . .', 5: 'A5 . . E5 . . A4 . . . . . . . . .'}, 'k.....h..k....h.'),
    # ---- inside the giant (in the ear a clockwork, an octave above the chimes; it is only a clock while they or the drum sound, see hush in src/ov_ear.asm)
    ear=(8, 0, 128, 0, '1 2 1 3 4 5 4 6 1 2 1 7', {1: 'A5 . E5 . C6 . E5 . B5 . E5 . A5 . . .', 2: 'G5 . E5 . A5 . E5 . G5 . D5 . E5 . . .', 3: 'G5 . E5 . D5 . B4 . C5 . B4 . A4 . . .', 4: 'C6 . . C6 B5 . A5 . G5 . . E5 G5 . . .',
         5: 'A5 . . A5 G5 . E5 . D5 . . E5 D5 . . .', 6: 'E5 . G#5 . B5 . D6 . C6 . B5 . G#5 . E5 .', 7: 'G5 . E5 . D5 . B4 . A4 . . A4 A4 . . .'}, 'k.h.k.h.k.h.k.hh'),
    lung=(8, 0, 90, 0, '1 2 3 4', {1: 'D5 . F5 . A5 . C6 . . . . . . . . .', 2: 'A#5 . G5 . E5 . C5 . . . . . . . . .', 3: 'D5 . F5 . A5 . D6 . . . . . . . . .', 4: 'C#6 . A5 . G5 . E5 . . . . . . . . .'}, 'k.......h.h.hhhh'),
    heart=(6, 0, 110, 0, '1 2 3 4 1 2 3 5', {1: '. . . . G5 . . . . . D#5 . F5 . . .', 2: '. . . . D5 . . . . . . . C5 . D5 .', 3: '. . . . G5 . . . . . G#5 . G5 . . .', 4: '. . . . F5 . D#5 . . . . . D5 . . .', 5: '. . . . D5 . B4 . . . . . C5 . . .'}, 'k.k.....k.k...h.'),
    hand=(8, 0, 100, 0, '1 2 1 2 3 4 1 2', {1: 'B4 C#5 D5 E5 F#5 D5 F#5 . F5 C#5 F5 . E5 C5 E5 .', 2: 'B4 C#5 D5 E5 F#5 D5 F#5 B5 A5 F#5 D5 F#5 A5 . . .', 3: 'F#5 G#5 A#5 B5 C#6 A#5 C#6 . D6 A#5 D6 . C#6 A#5 C#6 .', 4: 'F#5 G#5 A#5 B5 C#6 A#5 C#6 . D6 A#5 D6 . C#6 . . .'}, 'k...h...k...h...'),
    dream=(8, 0, 120, 0, '1 2 3 4 1 2 3 9 5 6 7 8', {1: 'E5 . A4 C5 G5 . C5 . A5 . E5 C5 G5 . A5 .', 2: 'G5 . B4 . E5 . B4 . D5 . B4 G4 E5 . D5 .', 3: 'C5 . A4 C5 D5 . A4 . E5 . C5 A4 G5 . E5 .', 4: 'D5 . B4 D5 . E5 D5 . B4 . G4 B4 D5 . . .',
           5: 'A5 . F5 C5 A5 . F5 . C6 . A5 F5 A5 . G5 .', 6: 'G5 . E5 B4 G5 . E5 . A5 . E5 B4 G5 . . .', 7: 'F5 . D5 A4 F5 . D5 . A5 . F5 D5 E5 . D5 .', 8: 'E5 . B4 G#4 E5 . B4 . G#5 . E5 B4 D5 . B4 .', 9: 'D5 . B4 D5 . E5 D5 . C5 . A4 . A4 . . .'}, 'k..h..h.k..h..h.'),
    boss=(6, 0, 128, 0, '1 2 1 2 3 4 1 2', {1: 'E5 . E5 E5 . E5 . G5 . E5 . A#5 . A5 G5 .', 2: 'E5 . E5 E5 . E5 . D5 . D#5 . E5 . . . .', 3: 'A5 . A5 A5 . A5 . C6 . A5 . D#6 . D6 C6 .', 4: 'B5 . B5 . A#5 . A#5 . A5 . G#5 . G5 . F#5 .'}, 'k..hk.h.k..hk.hh'),
    home=(4, 0, 90, 10, '1 2 3 4', {1: 'C5 E5 G5 C6 E6 C6 G5 E5', 2: 'A4 C5 E5 A5 C6 A5 E5 C5', 3: 'F4 A4 C5 F5 A5 F5 C5 A4', 4: 'G4 B4 D5 G5 B5 G5 D5 B4'}, '........'),
    # ---- the glass turns (src/ov_turn.asm): the sand runs in, and bursts
    turn=(2, 0, 110, 0, '1 2 3 4', {1: 'A4 . C5 . D5 . E5 . G5 . A5 .', 2: 'C6 . D6 . A5 C6 D6 E6 . . E6 D6', 3: 'C6 . A5 . G5 . A5 . . . E5 .', 4: '. . . . . . . . . . . .'}, '............'))
NAMES = list(TUNES); LAND = ['vale', 'wood', 'moor', 'marsh', 'head', 'coast', 'ash', 'stare', 'fair', 'march', 'empty', 'bones']; assert NAMES[:12] == LAND
#        wood     moor     head     vale     marsh    coast, in each age
WHERE = [['wood', 'moor', 'head', 'vale', 'marsh', 'coast'], ['ash', 'ash', 'stare'] * 2, ['fair', 'fair', 'march'] * 2, ['empty', 'empty', 'bones'] * 2]
TUNEAT = 278; RATE = 3546900 / 163                                                     # the tune lies behind the player; a sample takes 163 T, all told
def midi(s): return 12 * (int(s[-1]) + 1) + 'C C# D D# E F F# G G# A A# B'.split().index(s[:-1])
def steps(n):
    """-> fields to a step, [(note or None, drum, hat)]"""
    sp, tr, w, b, order, bars, drums = TUNES[n]; o = []
    for k in order.split():
        t = bars[int(k) if k.isdigit() else k].split(); assert len(t) == len(drums), (n, k, len(t), len(drums)); o += [(None if v == '.' else midi(v) + tr, d in 'kb', d in 'hb') for v, d in zip(t, drums)]
    return sp, o
def data(n):
    sp, o = steps(n); w, b = TUNES[n][2:4]; notes = sorted({m for m, _, _ in o if m}); assert len(notes) < 31 and sp % 2 == 0; st = lambda f: round(f * 65536 / RATE); w2 = lambda v: bytes((v & 255, v >> 8 & 255))
    tab = b''.join(w2(st(440 * 2 ** ((m - 69) / 12))) for m in notes); return bytes((sp, w)) + w2(st(b)), tab, bytes((notes.index(m) + 1 if m else 0) | 32 * k | 64 * h for m, k, h in o) + b'\x80'
MOST = 34                                                                              # room for 17 notes
def sectors(player):
    o = b''
    for n in NAMES: h, tab, s = data(n); assert len(tab) <= MOST, (n, len(tab)); t = player.ljust(TUNEAT, b'\0') + h + tab.ljust(MOST, b'\0') + s; assert len(t) <= 512, (n, len(t)); o += t.ljust(512, b'\0')
    return o
def const(): return dict(TUNESEQ=0x7800, TUNEPLAY=0x7803, TUNETURN=0x7806, TUNEHM=30812, TUNETM=30898, TUNEDM=30909, TUNEAT=TUNEAT, T_SPEED=0x7800 + TUNEAT, T_WIDTH=0x7801 + TUNEAT, T_BEND=0x7802 + TUNEAT, T_NOTES=0x7804 + TUNEAT, T_STEPS=0x7804 + TUNEAT + MOST, TN_LAND=len(LAND), W_EAR=TUNES['ear'][2], **{'TN_' + n.upper(): i + 1 for i, n in enumerate(NAMES)})
if __name__ == '__main__':
    for n in NAMES: sp, o = steps(n); print('%-7s %4d steps %5.1f s, a note every %.2f s' % (n, len(o), len(o) * sp / 50.18, len(o) * sp / 50.18 / max(1, sum(m is not None for m, _, _ in o)) if any(m for m, _, _ in o) else 0))
