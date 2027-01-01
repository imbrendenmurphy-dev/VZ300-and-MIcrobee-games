"""What is heard while we play: short blips on a steady beat (src/blip.asm, from TORWAKE 1.7), a tune for every region, cold and warm.  tools/music.py has the jingles, for still pictures.
NEVER again two voices taking turns on the speaker, or held notes from ticks spread through the drawing: that is the buzz the user rejected in HADAL, TORWAKE and here.
A tune: fields to a step (50 a second; even), semitones to move it, width of the pulse at first (128 is half: full and round; less is thinner), bend in Hz each 1.3 ms (up: bubbles, drips), its bars in order, the bars themselves
(a note or . for each step), and the drums, one pattern for all bars or a dict (k the drum, h the hat, b both).  All of it is this game's own, grown from the hearth's five notes: A C E D G."""
HEARTH = {1: 'A4 . C5 . E5 . . D5 . . G5 . E5 . . .', 2: 'D5 . E5 . C5 . . A4 . . . . C5 . D5 .', 3: 'A4 . C5 . E5 . . G5 . . A5 . G5 . E5 .', 4: 'D5 . . C5 . . B4 . A4 . . . . . . .'}
TUNES = dict(
    title=(6, 0, 110, 0, '1 2 3 4 1 2 3 4 5 6 7 8', {**HEARTH, 5: 'F5 . . A5 . . F5 . E5 . . C5 . . E5 .', 6: 'D5 . . F5 . . D5 . B4 . . G4 . . B4 .', 7: 'C5 . E5 . A5 . . G5 . . E5 . D5 . C5 .', 8: 'B4 . . D5 . . C5 . A4 . . . . . . .'}, 'k...h...k.k.h...'),
    opening=(8, 0, 80, 30, '1 2 3 4', {1: 'A4 . . E5 . . . . D5 . . . . . . .', 2: 'C5 . . G5 . . . . E5 . . . . . . .', 3: 'A4 . . E5 . . A5 . G5 . . . E5 . . .', 4: 'F5 . . E5 . . . . B4 . . . . . . .'}, 'k.......h.....h.'),
    # ---- the Stacks: the theme itself, in drips, then as a dance
    stacks0=(6, 0, 90, 40, '1 2 3 4 1 2 5 6', {1: 'A4 . . C5 . . E5 . . . . . D5 . . .', 2: 'G5 . . . E5 . . . . . C5 . . . . .', 3: 'A4 . . C5 . . E5 . . . . . A5 . . .', 4: 'G5 . . . D5 . . . . . E5 . . . . .', 5: 'F5 . . E5 . . C5 . . . . . D5 . . .', 6: 'B4 . . . C5 . A4 . . . . . . . . .'}, 'k.....h...k...h.'),
    stacks1=(6, 0, 110, 6, '1 2 3 4 1 2 3 4 5 6 7 8', {**HEARTH, 5: 'C6 . . A5 . . G5 . . . E5 . G5 . . .', 6: 'A5 . . G5 . . E5 . . . D5 . E5 . . .', 7: 'F5 . . E5 . . D5 . C5 . . . D5 . E5 .', 8: 'G4 . B4 . D5 . . C5 . . A4 . A4 . . .'}, 'k..hk.h.k..hk.h.'),
    # ---- the Orchard: in three
    orchard0=(8, 0, 80, 30, '1 2 3 4 1 2 5 6', {1: 'E5 . . C5 . . A4 . . . . .', 2: 'D5 . . B4 . . G4 . . . . .', 3: 'E5 . . C5 . . F5 . . . . .', 4: 'E5 . . B4 . . . . . . . .', 5: 'A5 . . E5 . . F5 . . D5 . .', 6: 'E5 . . B4 . . A4 . . . . .'}, 'k.....h...h.'),
    orchard1=(6, 0, 110, 10, '1 2 3 4 1 2 5 6 7 8 7 6', {1: 'C5 . E5 G5 . E5 A5 . G5 E5 . .', 2: 'D5 . F5 A5 . F5 G5 . E5 D5 . .', 3: 'C5 . E5 G5 . E5 A5 . B5 C6 . .', 4: 'B5 . G5 A5 . F5 G5 . . . . .', 5: 'E5 . G5 C6 . B5 A5 . G5 F5 . D5', 6: 'E5 . D5 B4 . D5 C5 . . . . .', 7: 'A5 . A5 G5 . E5 F5 . F5 E5 . C5', 8: 'D5 . D5 E5 . F5 G5 . . . . .'}, 'k..h..k.hh..'),
    # ---- the Well: drops falling, one down each step of the shaft
    well0=(6, 0, 70, 70, '1 2 3 4', {1: 'E6 . . . B5 . . . G5 . . . . . E5 .', 2: 'D6 . . . A5 . . . F5 . . . . . . .', 3: 'C6 . . . G5 . . . E5 . . . . . C5 .', 4: 'B5 . . . F#5 . . . D#5 . . . . . B4 .'}, 'k.........h.....'),
    well1=(6, 0, 90, 60, '1 2 3 4 1 2 5 6', {1: 'E5 . G5 . B5 . . E5 . . G5 . . . B5 .', 2: 'D5 . F5 . A5 . . D5 . . F5 . . . A5 .', 3: 'C5 . E5 . G5 . . C5 . . E5 . . . G5 .', 4: 'B4 . D5 . G5 . F5 . D5 . . . B4 . . .', 5: 'A4 . C5 . E5 . . A5 . . G5 . . . E5 .', 6: 'F5 . E5 . D5 . . B4 . . E5 . . . . .'}, 'k..k..h.k..k..h.'),
    # ---- the Foundry: hammers
    foundry0=(8, 0, 128, 0, '1 2 1 3', {1: 'A4 . A4 . . . C5 . A4 . . . . . G4 .', 2: 'A4 . A4 . . . D5 . D#5 . D5 . . . . .', 3: 'A4 . A4 . . . E5 . D#5 . D5 . C5 . . .'}, 'k.....h.k.h.....'),
    foundry1=(6, 0, 128, 0, '1 2 1 3 1 2 1 3 4 5 4 6', {1: 'A4 . A4 C5 . . D5 . D#5 . D5 . C5 . . .', 2: 'A4 . A4 C5 . . D5 . E5 . . . G5 . . .', 3: 'A5 . G5 . E5 . D5 . D#5 . D5 . C5 . . .', 4: 'E5 . E5 G5 . . A5 . . . G5 . E5 . . .', 5: 'D5 . D5 F5 . . G5 . . . F5 . D5 . . .', 6: 'B4 . D5 . E5 . . . G#4 . B4 . E5 . . .'}, 'k.hhk.h.k.hhk.b.'),
    # ---- the Choir: broken chords, like bells far off
    choir0=(8, 0, 70, 0, '1 2 3 4', {1: 'A4 . E5 . C6 . . . B5 . . . E5 . . .', 2: 'G4 . D5 . B5 . . . A5 . . . D5 . . .', 3: 'F4 . C5 . A5 . . . G5 . . . C5 . . .', 4: 'E5 . . . G#5 . . . B5 . . . . . . .'}, '........h.......'),
    choir1=(6, 0, 90, 0, '1 2 3 4 1 2 5 6', {1: 'A4 C5 E5 A5 . . E5 . C6 . . . A5 . . .', 2: 'G4 B4 D5 G5 . . D5 . B5 . . . G5 . . .', 3: 'F4 A4 C5 F5 . . C5 . A5 . . . F5 . . .', 4: 'E5 . G#5 . B5 . . . D6 . C6 . B5 . . .', 5: 'F5 A5 C6 . . . A5 . D6 . C6 . A5 . . .', 6: 'G#5 . B5 . E5 . . . A5 . . . . . . .'}, 'k.......h...k.h.'),
    # ---- the Sleepers: a cradle song, slow breathing under it
    sleepers0=(10, 0, 80, 0, '1 2 3 4', {1: 'E5 . C5 . A4 .', 2: 'G5 . E5 . . .', 3: 'D5 . B4 . G4 .', 4: 'A4 . . . . .'}, 'k...h.'),
    sleepers1=(8, 0, 100, 0, '1 2 3 4 1 2 5 6 7 8 5 6', {1: 'A4 . C5 E5 . D5', 2: 'G5 . E5 . . .', 3: 'A4 . C5 E5 . G5', 4: 'D5 . . . . .', 5: 'F5 . E5 D5 . B4', 6: 'A4 . . . . .', 7: 'C6 . B5 A5 . G5', 8: 'E5 . G5 . . .'}, 'k.hk.h'),
    # ---- the Hull: thin and high, the hull ticking as it cools
    hull0=(8, 0, 60, -8, '1 2 1 3', {1: 'E5 . . . . . B5 . A5 . . . . . . .', 2: 'E5 . . . . . D6 . B5 . . . . . . .', 3: 'F5 . . . . . C6 . G#5 . . . E5 . . .'}, 'h..h......h...k.'),
    hull1=(6, 0, 90, 0, '1 2 3 4 1 2 3 5', {1: 'E5 . . B5 . . A5 . . . E5 . . . G5 .', 2: 'F#5 . . B5 . . D6 . . . B5 . . . . .', 3: 'E5 . . C6 . . B5 . . . G5 . . . A5 .', 4: 'F#5 . . D#5 . . B4 . . . . . D#5 . F#5 .', 5: 'G5 . . F#5 . . E5 . . . . . E5 . . .'}, 'k..k..h.k..k..hh'),
    # ---- the Heart: the theme over a heartbeat; then the race home
    heart0=(8, 0, 120, 0, '1 2 3 4', {1: '. . . . A4 . C5 . E5 . . . D5 . . .', 2: '. . . . G5 . . . E5 . . . . . . .', 3: '. . . . A4 . C5 . F5 . . . E5 . . .', 4: '. . . . D5 . . . B4 . . . . . . .'}, 'k.k.......h.....'),
    race=(4, 0, 110, 0, '1 1 2 3 1 1 4 5', {1: 'A4 . A4 . C5 . A4 . E5 . D5 . C5 . D5 .', 2: 'F5 . F5 . E5 . C5 . D5 . C5 . A4 . C5 .', 3: 'B4 . D5 . G#5 . . . E5 . D5 . B4 . G#4 .', 4: 'A5 . G5 . E5 . G5 . A5 . . . C6 . A5 .', 5: 'G#5 . E5 . B4 . D5 . C5 . B4 . A4 . . .'}, 'k.h.k.h.k.h.k.hh'),
    # ---- the guardians, by turns
    fight0=(6, 0, 128, 0, '1 2 1 3 4 5 4 3', {1: 'A4 . A4 A4 . . A#4 . A4 . . . E5 . D#5 .', 2: 'A4 . A4 A4 . . C5 . A#4 . . . A4 . . .', 3: 'E5 . F5 . E5 . D#5 . E5 . . . G#4 . B4 .', 4: 'D5 . D5 D5 . . D#5 . D5 . . . A5 . G#5 .', 5: 'D5 . D5 D5 . . F5 . D#5 . . . D5 . . .'}, 'k..hk.h.k..hk.hh'),
    fight1=(6, 0, 128, 0, '1 1 2 3 1 1 4 5', {1: 'E5 . E5 . G5 . E5 . . A#5 . A5 . . G5 .', 2: 'A5 . A5 . C6 . A5 . . D#6 . D6 . . C6 .', 3: 'B5 . . A#5 . . A5 . . G#5 . . G5 . F#5 .', 4: 'C5 . C5 . D#5 . C5 . . F#5 . F5 . . D#5 .', 5: 'D5 . . D#5 . . F5 . . F#5 . . B5 . . .'}, 'k.h.k..hk.h.k.b.'),
    fight2=(6, 0, 110, 20, '1 2 1 3 4 5 4 3', {1: 'A5 . E5 . C5 . A4 . . . C5 . E5 . . .', 2: 'G#5 . E5 . B4 . G#4 . . . B4 . E5 . . .', 3: 'D5 . D#5 . E5 . . . G#5 . B5 . . . E5 .', 4: 'F5 . . F5 . . E5 . F5 . . . A5 . . .', 5: 'E5 . . E5 . . D5 . E5 . . . G5 . . .'}, 'k...k..hk...k.hh'),
    home=(6, 0, 110, 6, '1 2 3 4 1 2 5 6', {1: 'C5 . E5 . G5 . . E5 . . A5 . G5 . . .', 2: 'F5 . . A5 . . G5 . E5 . . . . . . .', 3: 'C5 . E5 . G5 . . E5 . . C6 . B5 . . .', 4: 'A5 . . G5 . . E5 . D5 . . . . . . .', 5: 'A5 . . C6 . . B5 . G5 . . . A5 . . .', 6: 'G5 . . E5 . . D5 . C5 . . . . . . .'}, 'k...h...k.k.h...'))
NAMES = list(TUNES); PLACES = ['stacks', 'orchard', 'well', 'foundry', 'choir', 'sleepers', 'hull', 'heart']
def here(r, warm): return NAMES.index('race' if (r, warm) == (7, 1) else PLACES[r] + str(warm)) + 1
TUNEAT = 278; RATE = 3546900 / 163; MOST = 34                                          # the tune lies behind the player; a sample takes 163 T, all told; room for 17 notes
def midi(s): return 12 * (int(s[-1]) + 1) + 'C C# D D# E F F# G G# A A# B'.split().index(s[:-1])
def steps(n):
    """-> fields to a step, [(note or None, drum, hat)]"""
    sp, tr, w, b, order, bars, drums = TUNES[n]; o = []
    for k in order.split():
        t = bars[int(k)].split(); assert len(t) == len(drums), (n, k, len(t), len(drums)); o += [(None if v == '.' else midi(v) + tr, d in 'kb', d in 'hb') for v, d in zip(t, drums)]
    return sp, o
def w2(v): return bytes((v & 255, v >> 8 & 255))
def data(n):
    sp, o = steps(n); w, b = TUNES[n][2:4]; notes = sorted({m for m, _, _ in o if m}); assert len(notes) < 31 and sp % 2 == 0; st = lambda f: round(f * 65536 / RATE)
    return bytes((sp, w)) + w2(st(b)), b''.join(w2(st(440 * 2 ** ((m - 69) / 12))) for m in notes), bytes((notes.index(m) + 1 if m else 0) | 32 * k | 64 * h for m, k, h in o) + b'\x80'
def sectors(player):
    o = b''; assert len(player) <= TUNEAT, len(player)
    for n in NAMES: h, tab, s = data(n); assert len(tab) <= MOST, (n, len(tab)); t = player.ljust(TUNEAT, b'\0') + h + tab.ljust(MOST, b'\0') + s; assert len(t) <= 512, (n, len(t)); o += t.ljust(512, b'\0')
    return o
def const(): return dict(TUNESEQ=0x7800, TUNEPLAY=0x7803, TUNEAT=TUNEAT, T_SPEED=0x7800 + TUNEAT, T_WIDTH=0x7801 + TUNEAT, T_BEND=0x7802 + TUNEAT, T_NOTES=0x7804 + TUNEAT, T_STEPS=0x7804 + TUNEAT + MOST, S_FIGHT=NAMES.index('fight0') + 1, **{'S_' + n.upper(): NAMES.index(n) + 1 for n in ('title', 'opening', 'home')})
if __name__ == '__main__':
    for n in NAMES: sp, o = steps(n); print('%-9s %4d steps %5.1f s, a note every %.2f s, a sound every %.2f' % (n, len(o), len(o) * sp / 50.18, len(o) * sp / 50.18 / sum(m is not None for m, _, _ in o), len(o) * sp / 50.18 / sum(any(q) for q in o)))
