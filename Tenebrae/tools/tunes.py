"""What is heard while she plays: short blips on a steady beat (src/blip.asm, HIBERNAUT 1.1's, from TORWAKE 1.7).
NEVER again two voices taking turns on the speaker, or held notes from ticks spread through the drawing: that is the buzz the user rejected in HADAL, TORWAKE and HIBERNAUT 1.0.
A tune: fields to a step (50 a second; even), semitones to move it, width of the pulse at first (128 is half: full and round; less is thinner), bend in Hz each 1.3 ms (up: bubbles, drips), its bars in order, the bars themselves
(a note or . for each step), and the drums, one pattern for all bars (k the drum, h the hat, b both).  The user has heard the Clock Tower's and the Escapement's and approved of them.  Which tune belongs where: SONGS.
Turned over, a tune either runs backwards or is hung upside down (mirror: every step up is a step down; the white keys are symmetrical about D, so minor turns into a strange major)"""
def backwards(t): sp, tr, w, b, order, bars, drums = t; return sp, tr, w, b, ' '.join(order.split()[::-1]), {k: ' '.join(v.split()[::-1]) for k, v in bars.items()}, drums[::-1]
def mirror(t, up=0): return t[0], 124 + up - t[1], *t[2:5], t[5], t[6], 'upside down'
TUNES = dict(
    # ---- the Clock Tower: tick, tock, and the wheels between; every so often it strikes.  Turned over, the very same tune runs backwards
    tower=(6, 0, 90, 0, '1 2 1 3 4 5 4 6', {1: 'A4 . E5 . C5 . E5 . A4 . E5 . B4 . E5 .', 2: 'A4 . F5 . C5 . F5 . B4 . E5 . G#4 . E5 .', 3: 'C5 . A5 . E5 . A5 . D5 . G5 . B4 . G5 .',
        4: 'A5 . . G5 . . F5 . E5 . . . E6 . . .', 5: 'F5 . . E5 . . D5 . C5 . . . E6 . . .', 6: 'D5 . . C5 . . B4 . G#4 . B4 . E5 . . .'}, 'h...k...h...k.h.'),
    # ---- the Keep: home.  A march for a harpsichord nobody has tuned
    keep=(6, 0, 128, 0, '1 2 1 3 1 2 4 3 5 2 6 3', {1: 'D5 . A4 . D5 . E5 . F5 . . E5 D5 . A4 .', 2: 'A#4 . D5 . F5 . . . E5 . D5 . C5 . . .', 3: 'A4 . C#5 . E5 . G5 . F5 . E5 . C#5 . A4 .',
        4: 'D5 . F5 . A5 . . . G5 . F5 . E5 . C#5 .', 5: 'F5 . A5 . D6 . . . C6 . A5 . F5 . . .', 6: 'G5 . A#5 . D6 . . . A5 . G5 . E5 . C#5 .'}, 'k...h...k...h.h.'),
    # ---- the Outer Wall: a rider who never arrives
    wall=(6, 0, 110, 0, '1 2 1 3 1 2 1 4 5 6 3 4', {1: 'E5 . E5 E5 G5 . E5 . B5 . A5 . G5 . F#5 .', 2: 'E5 . E5 E5 G5 . E5 . D5 . . D5 F#5 . D5 .', 3: 'C5 . C5 C5 E5 . G5 . A5 . G5 . E5 . . .',
        4: 'B4 . B4 B4 D#5 . F#5 . A5 . F#5 . D#5 . . .', 5: 'G5 . . G5 B5 . D6 . C6 . B5 . A5 . G5 .', 6: 'F#5 . . F#5 A5 . C6 . B5 . A5 . F#5 . D#5 .'}, 'k.hhk...k.hhk...'),
    # ---- the Throne: slow, and too large for the room
    throne=(8, 0, 128, 0, '1 2 1 3 4 5 2 6', {1: 'C5 . . G4 . . C5 . D#5 . . . D5 . C5 .', 2: 'G#4 . . C5 . . D#5 . G5 . . . F5 . D#5 .', 3: 'F5 . . C5 . . G#4 . B4 . . . D5 . G4 .',
        4: 'C5 . . D#5 . . G5 . C6 . . . B5 . . .', 5: 'A#5 . . G5 . . D#5 . G#5 . . . G5 . F5 .', 6: 'D#5 . . C5 . . F#5 . G5 . . . B4 . . .'}, 'k.....k.k...h...'),
    # ---- the Theatre: on tiptoe, with a limp
    theatre=(6, 0, 100, 0, '1 2 1 4 1 2 3 4 5 6 5 2', {1: 'G5 . A#5 D6 . A#5 G5 . F#5 G5 . .', 2: 'C6 . A5 F#5 . A5 D5 . D#5 D5 . .', 3: 'G5 . A#5 D6 . A#5 C#6 . . D6 . .',
        4: 'A5 . C6 D#6 . C6 D6 . C6 A5 . F#5', 5: 'D#5 . G5 A#5 . G5 D5 . G5 A#5 . G5', 6: 'C5 . D#5 G5 . D#5 D5 . F#5 A5 . .'}, 'k..h.hk..h..'),
    # ---- the Ballroom: a waltz, one dancer short
    waltz=(4, 0, 120, 0, '1 2 1 3 5 6 7 4 1 2 1 3 5 6 7 8', {1: 'A5 . . . C5 . E5 . C5 . E5 .', 2: 'G#5 . . . B4 . E5 . B4 . D5 .', 3: 'A5 . . B5 C6 . E5 . A5 . E5 .', 4: 'B5 . . . G#5 . E5 . D5 . B4 .',
        5: 'F5 . . . A4 . D5 . A4 . D5 .', 6: 'E5 . . . A4 . C5 . A4 . C5 .', 7: 'D5 . . . G#4 . B4 . E5 . B4 .', 8: 'A4 . . . C5 . E5 . A5 . . .'}, 'k...h...h...'),
    # ---- the Glasshouse: thin, high and brittle
    glass=(6, 0, 64, 0, '1 2 1 3 1 2 5 4', {1: 'F5 . A5 . B5 . E6 . B5 . A5 . B5 . . .', 2: 'E5 . G5 . B5 . D6 . B5 . G5 . B5 . . .', 3: 'D5 . F5 . A5 . C6 . E6 . . . D6 . C6 .',
        4: 'E5 . G#5 . B5 . D6 . F6 . . . E6 . B5 .', 5: 'C6 . E6 . . . B5 . D6 . . . A5 . C6 .'}, '........h.....h.'),
    # ---- the Cistern: a boat song; the water lifts it and sets it down.  (Until 1.2 there were only drips here, slow and bent upwards: the user sent them back, and the Catacombs' slow heart with them)
    drips=(6, 0, 116, 0, '1 2 3 4 1 5 6 2 3 1 4 7 5 6 3 4', {1: 'B4 . F#5 B5 . F#5 D6 . C#6 B5 . F#5', 2: 'B4 . G5 B5 . G5 D6 . B5 G5 . .', 3: 'B4 . E5 G5 . B5 E6 . D6 B5 . G5',
        4: 'A#4 . E5 F#5 . A#5 C#6 . A#5 F#5 . E5', 5: 'A4 . F#5 A5 . D6 F#6 . E6 D6 . A5', 6: 'A4 . E5 A5 . C#6 E6 . C#6 A5 . E5', 7: 'F#5 . . B5 . . A#5 . F#5 C#5 . .'}, 'k.....h..h..'),
    # turned over, the same boat song has the water falling from above
    spird=(6, 0, 104, 0, '1 2 3 4 1 2 5 4 3 5 1 2 3 4 5 6', {1: 'F#6 . D6 B5 . F#5 D6 . B5 F#5 . D5', 2: 'E6 . C#6 A5 . E5 C#6 . A5 E5 . C#5', 3: 'D6 . B5 G5 . D5 B5 . G5 D5 . B4',
        4: 'C#6 . A#5 F#5 . C#5 E5 . F#5 A#5 . C#6', 5: 'E6 . B5 G5 . E5 G5 . B5 D6 . B5', 6: 'B5 . . F#5 . . D5 . C#5 B4 . .'}, 'k.....h..h..'),
    # ---- the Catacombs: bones dance, and rattle on the off beats
    tombs=(6, 0, 96, 0, '1 2 1 3 4 5 6 3 1 2 6 3', {1: 'F#5 . . C#5 . . A5 . G#5 . . F#5 . . F5 .', 2: 'F#5 . . C#5 . . B5 . A5 . . G#5 . . F#5 .', 3: 'G#5 . C#5 G#5 . C#5 F5 . G#5 . B5 . A5 . G#5 .',
        4: 'C#6 . F#5 C#6 . F#5 B5 . A5 . F#5 A5 . F#5 G#5 .', 5: 'B5 . E5 B5 . E5 A5 . G#5 . E5 G#5 . E5 F#5 .', 6: 'A5 . D5 A5 . D5 G#5 . F#5 . D5 F#5 . D5 E5 .'}, 'k..h..k.k..h..hh'),
    # turned over, they remember being people: the same steps, in a major that keeps slipping
    sbmot=(6, 0, 84, 0, '1 2 1 3 5 4 6 3 1 2 4 3', {1: 'A5 . . E5 . . C#6 . B5 . . A5 . . G#5 .', 2: 'A5 . . E5 . . D6 . C#6 . . B5 . . A5 .', 3: 'B5 . E5 B5 . E5 G#5 . B5 . D6 . C#6 . B5 .',
        4: 'A5 . D5 A5 . D5 F5 . A5 . D6 . C6 . A5 .', 5: 'C#6 . E5 C#6 . E5 B5 . A5 . E5 A5 . E5 G#5 .', 6: 'A#5 . D5 A#5 . D5 F5 . A#5 . D6 . A#5 . F5 .'}, 'k..h..k.k..h..hh'),
    # ---- the Kitchens: a jig on a hot floor
    fires=(6, 0, 110, 0, '1 2 1 4 3 4 3 5 1 2 5 4', {1: 'E5 . G#5 B5 . G#5 A5 . G#5 F5 . E5', 2: 'D5 . F5 A5 . F5 G#5 . F5 E5 . .', 3: 'A5 . C6 E6 . C6 B5 . A5 G#5 . E5',
        4: 'F5 . A5 C6 . A5 B5 . G#5 E5 . .', 5: 'E6 . D6 C6 . B5 C6 . B5 A5 . G#5'}, 'k..h..k.hh..'),
    # ---- the Organist: a hundred years of practice
    toccata=(4, 0, 128, 0, '1 2 1 3 4 5 2 3 4 3 1 5', {1: 'D5 . F5 . A5 . D6 . C#6 . A5 . E5 . C#5 .', 2: 'D5 . F5 . A#5 . D6 . A5 . F5 . D5 . . .', 3: 'G5 . A#5 . D6 . G5 . E5 . G5 . C#6 . A5 .',
        4: 'D6 . C#6 . D6 . A5 . A#5 . A5 . G5 . E5 .', 5: 'F5 . E5 . F5 . D5 . C#5 . E5 . A5 . . .'}, 'k.h.k.h.k.hhk.h.'),
    # ---- the Escapement: the same clock, wound far too tight
    fight=(4, 0, 120, 0, '1 1 2 1 3 3 4 2', {1: 'A4 . A4 . C5 . A4 . D#5 . . D5 . C5 . .', 2: 'A4 . A4 . C5 . A4 . F5 . . E5 . D#5 . .', 3: 'E5 . E5 . G5 . E5 . A#5 . . A5 . G5 . .', 4: 'G#5 . B5 . D6 . B5 . G#5 . E5 . B4 . G#4 .'}, 'k.h.k.hhk.h.k.hh'),
    # ---- the Last Waltz: twice as fast as anybody ought to turn
    lastwaltz=(4, 0, 110, 0, '1 2 1 3 4 1 5 3 2 4 5 6', {1: 'D5 . A5 A5 F5 . E5 . A5 A5 C#5 .', 2: 'D5 . A5 . D6 . C#6 . A5 . G5 .', 3: 'A#5 . G5 G5 D5 . A5 . F5 F5 D5 .',
        4: 'G#5 . D6 . F6 . E5 . A5 . C#6 .', 5: 'F6 . D6 . A5 . A#5 . . . A5 .', 6: 'D6 . . . A5 . D5 . . . A4 .'}, 'k.h.h.k.h.h.'),
    # ---- the Prompter: on tiptoe no longer, but the limp is still there
    prompter=(4, 0, 100, 0, '1 2 1 3 4 1 2 5 6 3 4 5', {1: 'G5 . A#5 G5 . D5 G5 . A#5 D6 . .', 2: 'C#6 . D6 A#5 . G5 F#5 . A5 D5 . .', 3: 'D#6 . D6 C6 . A5 D#5 . G5 C6 . .',
        4: 'F#5 A5 C6 D#6 . C6 D6 . A5 F#5 . D5', 5: 'G5 . G5 F#5 . F5 E5 . D#5 D5 . .', 6: 'G5 . D5 A#5 . G5 D6 . A#5 G5 . .'}, 'k..h.hk..hhh'),
    # ---- the Gardener's Wife: she hums while she works
    gardener=(4, 0, 84, 0, '1 2 1 3 4 5 4 6 1 2 5 6', {1: 'A5 . C6 . B5 . A5 . E5 . F5 . E5 . . .', 2: 'D5 . F5 . A5 . G5 . E5 . C5 . B4 . . .', 3: 'D5 . F5 . B5 . A5 . G#5 . B5 . E5 . . .',
        4: 'C6 . C6 B5 A5 . C6 . E6 . D6 . C6 . A5 .', 5: 'F5 . F5 G5 A5 . F5 . D6 . C6 . B5 . G5 .', 6: 'E5 . G#5 . B5 . E6 . D6 . B5 . G#5 . E5 .'}, 'k.h.k.h.k.h.k.hh'),
    # ---- the Ossuary: a dance for whoever has the bones for it
    ossuary=(4, 0, 92, 0, '1 1 2 3 1 4 5 3 2 4 5 6', {1: 'D5 . D5 A5 . D5 A#5 . A5 D5 . .', 2: 'F5 . F5 C6 . F5 D6 . C6 A5 . .', 3: 'E5 . E5 A#5 . G5 C#6 . A#5 E5 . .',
        4: 'D6 . A5 F5 . A5 D6 . E6 F6 . .', 5: 'E6 . C#6 A#5 . G5 A5 . C#6 E5 . .', 6: 'F6 E6 D6 C#6 . A#5 A5 . E5 D5 . .'}, 'k.hk.hk.hkhh'),
    # ---- the Drowned: a peal of bells, heard from below
    drowned=(4, 0, 104, 8, '1 2 1 3 4 5 1 6 4 3 5 6', {1: 'E6 . D6 . C6 . B5 . A5 . G5 . E5 . . .', 2: 'E6 . C6 . D6 . A5 . B5 . F5 . D5 . . .', 3: 'D6 . E6 . B5 . C6 . G5 . A5 . F5 . . .',
        4: 'A5 . A5 C6 . . A5 . F5 . F5 A5 . . F5 .', 5: 'G5 . G5 B5 . . G5 . E5 . E5 G5 . . E5 .', 6: 'F5 . A5 . D6 . F5 . E5 . B5 . E6 . . .'}, 'k.h.h.h.k.h.k.hh'),
    # ---- the Cook: a kitchen song, with a cleaver for a drum, and always a little too fast
    cook=(4, 0, 88, 0, '1 2 1 3 4 5 4 6 1 2 5 6', {1: 'A5 . E5 A5 . C6 B5 . G#5 E5 . .', 2: 'A5 . E5 A5 . C6 D6 . B5 G#5 . .', 3: 'C6 . A5 E5 . A5 G#5 . B5 A5 . .',
        4: 'F5 . A5 C6 . A5 E5 . A5 C6 . A5', 5: 'D5 . F5 A5 . F5 E5 . G#5 B5 . .', 6: 'E6 . D6 C6 . B5 A5 . G#5 A5 . .'}, 'k.hh.hk.hk.k'),
    # ---- the Gargoyle: wings, and a wind in the gutters
    gargoyle=(4, 0, 92, 0, '1 2 1 3 4 4 5 6 1 2 5 3', {1: 'E5 . E5 . B5 . . G5 . F#5 . E5 . . D#5 .', 2: 'E5 . E5 . B5 . . C6 . B5 . G5 . . F#5 .', 3: 'G5 . F#5 . E5 . . D#5 . F#5 . B5 . . . .',
        4: 'E6 . . D6 . . B5 . C6 . . B5 . . G5 .', 5: 'A5 . A5 . E6 . . C6 . B5 . A5 . . G5 .', 6: 'F#5 . G5 . A5 . . B5 . D#6 . B5 . . . .'}, 'k..hk.h.k..hk.hh'),
    # ---- the Lord: his own hall's tune, and in earnest now
    lord=(4, 0, 100, 0, '1 2 1 3 4 5 4 6 1 2 5 6', {1: 'C5 . C5 G5 . C5 D#5 . C5 . G#5 . G5 . D#5 .', 2: 'G#4 . G#4 D#5 . G#4 C5 . G#4 . F5 . D#5 . C5 .', 3: 'B4 . B4 G5 . B4 D5 . B4 . G#5 . G5 . D5 .',
        4: 'C6 . . B5 . . C6 . G5 . . G#5 . . G5 .', 5: 'F5 . F5 C6 . F5 G#5 . D#6 . D6 . C6 . G#5 .', 6: 'G5 . F5 D5 . B4 G5 . B5 . D6 . B5 . G5 .'}, 'k.hhk.hkk.hhk.hh'),
    # ---- the Portrait: the Keep's march, as somebody remembers it who was only painted
    portrait=(4, 0, 96, 0, '1 2 1 3 4 5 4 6 1 2 5 3', {1: 'D5 . A5 D5 . A5 F5 . E5 . F5 E5 D5 . A4 .', 2: 'A#4 . F5 A#4 . F5 D5 . C5 . D5 C5 A#4 . G4 .', 3: 'A4 . E5 A4 . E5 C#5 . G5 . F5 E5 C#5 . A4 .',
        4: 'D6 . . A5 . F5 D5 . C6 . . A5 . F5 C5 .', 5: 'A#5 . . G5 . D5 A#4 . A5 . . F5 . D5 A4 .', 6: 'G5 . A5 . A#5 . G5 . E5 . G5 . C#5 . E5 .'}, 'k..hk.h.k.hhk.h.'),
    # ---- the Index: up the shelf, down the shelf, and the stamp
    index=(4, 0, 84, 0, '1 2 1 3 4 5 4 6 1 2 5 3', {1: 'G4 . A4 . A#4 . C5 . D5 D5 . D5 . . G5 .', 2: 'D#5 . D5 . C5 . A#4 . A4 A4 . A4 . . D5 .', 3: 'D5 . F#5 . A5 . C6 . A#5 A#5 . A5 . . G5 .',
        4: 'D6 . C6 . A#5 . A5 . G5 G5 . D5 . . A#4 .', 5: 'C5 . D#5 . G5 . A#5 . A5 A5 . F#5 . . D5 .', 6: 'G5 . D5 . A#4 . G4 . F#5 F#5 . A5 . . D6 .'}, 'k.h.k.h.kk.h.hk.'),
    # ---- the title: an old service, and the candles go out one by one
    vespers=(8, 0, 128, 0, '1 2 1 3 4 5 4 6', {1: 'D5 . . . F5 . E5 . D5 . . . A4 . . .', 2: 'D5 . . . F5 . G5 . A5 . . . . . . .', 3: 'A#4 . . . D5 . C5 . A4 . . . . . . .',
        4: 'A5 . . . C6 . A#5 . A5 . . . F5 . . .', 5: 'G5 . . . A#5 . A5 . G5 . . . D5 . . .', 6: 'E5 . . . G5 . F5 . E5 . C#5 . A4 . . .'}, 'k.......h.......'),
    # ---- how it began
    prologue=(8, 0, 116, 0, '1 2 3 4 1 2 5 6', {1: 'A4 . . . . . C5 . E5 . . . D5 . . .', 2: 'F4 . . . . . A4 . C5 . . . B4 . . .', 3: 'D5 . . . . . F5 . E5 . . . C5 . . .',
        4: 'B4 . . . . . D5 . G#4 . . . . . . .', 5: 'D5 . . . F5 . A5 . . . G5 . F5 . E5 .', 6: 'E5 . . . G#4 . B4 . . . . . . . . .'}, 'k...............'),
    # ---- it burns on: the Lord's own tune, at a walk, and it fits her
    crowned=(6, 0, 120, 0, '1 2 1 3 4 2 1 3', {1: 'C5 . . . G4 . . . D#5 . . . D5 . C5 .', 2: 'G#4 . . . C5 . . . D#5 . . . F5 . D#5 .', 3: 'G5 . . . F5 . D#5 . D5 . . . B4 . . .',
        4: 'C6 . . . G5 . . . G#5 . . . G5 . D#5 .'}, 'k...k...k.k.k...'),
    # ---- it is out: morning
    morning=(8, 0, 128, 0, '1 2 3 4 1 2 5 6', {1: 'D5 . F#5 . A5 . . . B5 . A5 . F#5 . . .', 2: 'G5 . B5 . D6 . . . C#6 . A5 . . . . .', 3: 'E5 . G5 . B5 . . . A5 . G5 . E5 . . .',
        4: 'F#5 . E5 . D5 . . . A4 . . . . . . .', 5: 'B5 . . . A5 . . . G5 . F#5 . E5 . . .', 6: 'D5 . . . F#5 . . . D5 . . . . . . .'}, '................'),
    # ---- it is carried out: a road
    road=(6, 0, 110, 0, '1 2 1 3 4 5 4 6', {1: 'G5 . D5 G5 . A5 B5 . A5 G5 . .', 2: 'E5 . G5 C6 . B5 A5 . G5 A5 . .', 3: 'A5 . F#5 D5 . F#5 G5 . . . . .',
        4: 'D6 . B5 G5 . B5 C6 . A5 F#5 . A5', 5: 'B5 . G5 E5 . G5 A5 . F#5 D5 . .', 6: 'C6 . A5 F#5 . A5 G5 . . . . .'}, 'k..h..k..h..'))
SONGS = dict(TOP=('tower', 'rewot'), KEEP=('keep', 'peek'), OUTER=('wall', 'llaw'), THR=('throne', 'enorht'), THEATRE=('theatre', 'ertaeht'), DANCE=('waltz', 'ztlaw'), GLASSES=('glass', 'ssalg'), LAKE=('drips', 'spird'), TOMBS=('tombs', 'sbmot'), FIRES=('fires', 'serif'))      # standing, turned
OVER = dict(keep=7, throne=5, waltz=5, glass=12)                                        # these hang upside down, moved by so many semitones; the others run backwards
for a, b in SONGS.values():
    TUNES[b] = TUNES.pop(b) if b in TUNES else mirror(TUNES[a], OVER[a]) if a in OVER else backwards(TUNES[a])
NAMES = list(TUNES)
TUNEAT = 286; RATE = 3546900 / 163; MOST = 28                                          # the tune lies behind the player; a sample takes 163 T, all told; room for 14 notes
def midi(s): return 12 * (int(s[-1]) + 1) + 'C C# D D# E F F# G G# A A# B'.split().index(s[:-1])
def steps(n):
    """-> fields to a step, [(note or None, drum, hat)]"""
    sp, tr, w, b, order, bars, drums, *over = TUNES[n]; o = []; at = (lambda v: 2 * 74 + tr - 124 - midi(v)) if over else (lambda v: midi(v) + tr)
    for k in order.split():
        t = bars[int(k)].split(); assert len(t) == len(drums), (n, k, len(t), len(drums)); o += [(None if v == '.' else at(v), d in 'kb', d in 'hb') for v, d in zip(t, drums)]
    return sp, o
def w2(v): return bytes((v & 255, v >> 8 & 255))
def data(n):
    sp, o = steps(n); w, b = TUNES[n][2:4]; notes = sorted({m for m, _, _ in o if m}); assert len(notes) < 31 and sp % 2 == 0; st = lambda f: round(f * 65536 / RATE)
    return bytes((sp, w)) + w2(st(b)), b''.join(w2(st(440 * 2 ** ((m - 69) / 12))) for m in notes), bytes((notes.index(m) + 1 if m else 0) | 32 * k | 64 * h for m, k, h in o) + b'\x80'
def sectors(player):
    o = b''; assert len(player) <= TUNEAT, len(player)
    for n in NAMES: h, tab, s = data(n); assert len(tab) <= MOST, (n, len(tab)); t = player.ljust(TUNEAT, b'\0') + h + tab.ljust(MOST, b'\0') + s; assert len(t) <= 512, (n, len(t)); o += t.ljust(512, b'\0')
    return o
def const(): return dict(BP_M=0x7863, BP_A=0x78B9, BP_B=0x78C4, TUNESEQ=0x7800, TUNEPLAY=0x7803, TUNEAT=TUNEAT, T_SPEED=0x7800 + TUNEAT, T_WIDTH=0x7801 + TUNEAT, T_BEND=0x7802 + TUNEAT, T_NOTES=0x7804 + TUNEAT, T_STEPS=0x7804 + TUNEAT + MOST, **{'S_' + n.upper(): NAMES.index(n) + 1 for n in NAMES})
if __name__ == '__main__':
    for n in NAMES: sp, o = steps(n); print('%-9s %4d steps %5.1f s, a note every %.2f s, a sound every %.2f' % (n, len(o), len(o) * sp / 50.18, len(o) * sp / 50.18 / sum(m is not None for m, _, _ in o), len(o) * sp / 50.18 / sum(any(q) for q in o)))
