"""The sailing tune: short blips on a steady beat (src/blip.asm, from TORWAKE; data as in its tools/tunes.py).
Our own shanty.  With no gust caught only its notes are heard, with one the hat too, with two the drum (LAYERS in src/main.asm)."""
#        fields a step, semitones, width, bend, order, bars (a note or . for each step), drums (k drum, h hat, b both)
TUNES = dict(shanty=(6, 0, 110, 6, '1 2 3 4 1 2 5 6 7 8 3 4 7 8 5 6', {
    1: 'G4 . C5 D5 . E5 G5 . E5 D5 . C5', 2: 'A4 . C5 D5 . C5 A4 . . G4 . .', 3: 'G4 . C5 D5 . E5 G5 . A5 G5 . E5', 4: 'D5 . . E5 . C5 D5 . . . . .',
    5: 'F5 . E5 D5 . C5 A4 . C5 G4 . A4', 6: 'C5 . E5 D5 . B4 C5 . . . . .', 7: 'A5 . . G5 . E5 A5 . B5 C6 . .', 8: 'B5 . G5 A5 . F5 G5 . . E5 . .'}, 'k..h..k..h..'),
    # the night before the whale: a few notes, far apart.  After it: a lullaby, half awake.  Callow by day
    night=(11, 0, 60, 0, '1 2 1 3', {1: 'E4 . . . . . . D4 . . . .', 2: '. . G4 . . . . . . . . .', 3: '. . . A4 . . G4 . . . . .'}, '............'),
    lull=(11, 0, 80, 0, '1 2 3 4 1 2 5 6', {1: 'G4 . C5 D5 . . E5 . . . . .', 2: 'D5 . . C5 . . A4 . . . . .', 3: 'G4 . C5 D5 . . E5 . . G5 . .', 4: 'D5 . . . . . . . . . . .', 5: 'F5 . E5 D5 . . C5 . . A4 . .', 6: 'C5 . . . . . . . . . . .'}, '............'),
    callow=(8, 0, 90, 0, '1 2 1 3 4 4 1 3', {1: 'C5 . E5 . D5 . G4 . . . . .', 2: 'A4 . C5 . G4 . . . . . . .', 3: 'A4 . C5 . D5 . C5 . . . . .', 4: '. . . . . . . . . . . .'}, '............'),
    post=(7, 0, 80, 0, '1 2 1 3 4 4 5 3 4 4', {1: 'G4 . B4 D5 . B4 E5 . D5 . . .', 2: 'C5 . A4 B4 . G4 A4 . . . . .', 3: 'C5 . A4 F4 . A4 G4 . . . . .', 4: '. . . . . . . . . . . .', 5: 'E5 . C5 A4 . C5 B4 . D5 . . .'}, '............'),
    # the other islands: each a few bars of its own, and room to hear the place between them
    tamber=(6, 0, 90, 0, '1 2 1 3 5 1 2 1 4 5 5', {1: 'D5 . D5 F5 . D5 G5 . F5 D5 . .', 2: 'C5 . C5 E5 . C5 D5 . . . . .', 3: 'A5 . G5 F5 . D5 E5 . C5 D5 . .', 4: 'A4 . C5 D5 . F5 D5 . . . . .', 5: '. . . . . . . . . . . .'}, 'k..h..k..h..'),
    whistle=(9, 0, 60, 6, '1 5 2 5 1 3 5 4 5 5', {1: 'A5 . . E5 . . B5 . . . . .', 2: 'G5 . . D5 . . A5 . . . . .', 3: 'C6 . . B5 . A5 E5 . . . . .', 4: 'D5 . . E5 . . A4 . . . . .', 5: '. . . . . . . . . . . .'}, '............'),
    gloam=(10, 0, 70, 0, '1 4 2 4 1 3 4 4', {1: 'D4 . . F4 . . A4 . G#4 . . .', 2: 'D4 . . F4 . . E4 . . . . .', 3: 'A#4 . A4 F4 . . D4 . . . . .', 4: '. . . . . . . . . . . .'}, '............'),
    perpetua=(7, 0, 90, 0, '1 2 3 4 1 2 5 6 7 7', {1: 'E5 . . G#4 . . B4 . . . . .', 2: 'D5 . . F4 . . A4 . . . . .', 3: 'C#5 . . E4 . . A4 . B4 C#5 . .', 4: 'B4 . . . . . . . . . . .', 5: 'C#5 . D5 E5 . . F#5 . . E5 . .', 6: 'B4 . C#5 A4 . . . . . . . .', 7: '. . . . . . . . . . . .'}, 'k..h..k..h..'),
    cinder=(7, 0, 110, 0, '1 2 1 3 4 1 2 5 4 4', {1: 'E4 . E4 G4 . E4 A4 . . G4 . .', 2: 'E4 . E4 G4 . B4 A4 . . . . .', 3: 'D4 . D4 F#4 . A4 E4 . . . . .', 4: '. . . . . . . . . . . .', 5: 'B4 . A4 G4 . F#4 E4 . . . . .'}, 'k.....k..h..'),
    choir=(12, 0, 100, 4, '1 2 1 3 4', {1: 'G4 . . B4 . . D5 . . . . .', 2: 'C5 . . E5 . . D5 . . . . .', 3: 'A4 . . C5 . B4 G4 . . . . .', 4: '. . . . . . . . . . . .'}, '............'),
    bazaar=(6, 0, 80, 0, '1 2 1 3 5 4 2 4 3 5', {1: 'E5 F5 . E5 C5 . A4 . C5 E5 . .', 2: 'D5 E5 . D5 B4 . G#4 . B4 D5 . .', 3: 'C5 . B4 A4 . . . . . . . .', 4: 'A5 . G#5 A5 . E5 F5 . E5 D5 . .', 5: '. . . . . . . . . . . .'}, 'k..h.hk..h..'),
    goat=(6, 0, 70, 0, '1 2 1 3 4 4', {1: 'G4 . B4 G4 . B4 D5 . . B4 . .', 2: 'A4 . C5 A4 . C5 E5 . . . . .', 3: 'F#4 . A4 D5 . C5 G4 . . G4 . .', 4: '. . . . . . . . . . . .'}, 'k..h..k..h..'),
    # under the water, and under everything
    stair=(11, 0, 60, 0, '1 4 2 4 1 3 4 4', {1: 'A4 . . . . E5 . . D5 . . .', 2: 'A4 . . . . C5 . . B4 . . .', 3: 'F4 . . . . A4 . . E4 . . .', 4: '. . . . . . . . . . . .'}, '............'),
    pipes=(9, 0, 50, 8, '1 3 2 3 1 2 3 3', {1: 'E4 . B4 . . E5 . . B5 . . .', 2: 'D4 . A4 . . D5 . . F#5 . . .', 3: '. . . . . . . . . . . .'}, '............'),
    works=(10, 0, 70, 0, '1 3 2 3 3', {1: 'C4 . . D#4 . . F#4 . . . . .', 2: 'B3 . . D4 . . F4 . . . . .', 3: '. . . . . . . . . . . .'}, '............'),
    hold=(9, 0, 100, 0, '1 2 1 3 4', {1: 'E4 . . G4 . . E4 . . . . .', 2: 'D4 . . F4 . . D4 . . . . .', 3: 'C4 . . E4 . . B3 . . . . .', 4: '. . . . . . . . . . . .'}, 'k.....h.....'),
    kiln=(8, 0, 90, 0, '1 2 1 3 4', {1: 'E4 . F4 E4 . . B4 . . . . .', 2: 'E4 . F4 G4 . . F4 . . . . .', 3: 'D4 . E4 F4 . E4 E4 . . . . .', 4: '. . . . . . . . . . . .'}, 'k.....k..h..'),
    guard=(5, 0, 120, 0, '1 1 2 1 3 3 4 2', {1: 'E4 . E4 F4 . E4 G4 . E4 A#4 . .', 2: 'E4 . E4 F4 . E4 D4 . F4 E4 . .', 3: 'G4 . G4 G#4 . G4 B4 . G4 D5 . .', 4: 'C5 . B4 A4 . G4 F4 . . D4 . .'}, 'k.hk.hk.hkkh'),
    seabed=(12, 0, 70, 0, '1 5 2 5 3 5 4 5 5', {1: 'C5 . . G4 . . . . . . . .', 2: 'D5 . . A4 . . . . . . . .', 3: 'E5 . . D5 . . C5 . . . . .', 4: 'A4 . . . . . G4 . . . . .', 5: '. . . . . . . . . . . .'}, '............'))
TUNEAT = 278; RATE = 3546900 / 163; MOST = 34
def midi(s): return 12 * (int(s[-1]) + 1) + 'C C# D D# E F F# G G# A A# B'.split().index(s[:-1])
def data(n, player):
    sp, tr, w, bend, order, bars, drums = TUNES[n]; o = []
    for k in order.split():
        t = bars[int(k)].split(); assert len(t) == len(drums), (n, k, len(t)); o += [(None if v == '.' else midi(v) + tr, d in 'kb', d in 'hb') for v, d in zip(t, drums)]
    notes = sorted({m for m, _, _ in o if m}); st = lambda f: round(f * 65536 / RATE); w2 = lambda v: bytes((v & 255, v >> 8 & 255)); tab = b''.join(w2(st(440 * 2 ** ((m - 69) / 12))) for m in notes); assert len(tab) <= MOST and len(player) <= TUNEAT
    t = player.ljust(TUNEAT, b'\0') + bytes((sp, w)) + w2(st(bend)) + tab.ljust(MOST, b'\0') + bytes((notes.index(m) + 1 if m else 0) | 32 * k | 64 * h for m, k, h in o) + b'\x80'; assert len(t) <= 512, len(t); return t.ljust(512, b'\0')
BL = dict(hm=0x785C, ma=0x78B2, mb=0x78BD)                                # where the player keeps which lines may sound (build.py checks)
def const(): return dict(BL_HM=BL['hm'], BL_MA=BL['ma'], BL_MB=BL['mb'], TUNESEQ=0x7800, TUNEPLAY=0x7803, TUNEAT=TUNEAT, T_SPEED=0x7800 + TUNEAT, T_WIDTH=0x7801 + TUNEAT, T_BEND=0x7802 + TUNEAT, T_NOTES=0x7804 + TUNEAT, T_STEPS=0x7804 + TUNEAT + MOST)
