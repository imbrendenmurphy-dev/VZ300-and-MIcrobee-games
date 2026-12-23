"""FOX FORCE FIVE's own tune.  Notation as in V-MAX's tools/music.py: a bar is 16 steps; a letter = a note, '.' holds, '-' rests.
(root, major?, lead, drums) a bar.  6 fields a step: a bar is 48 pictures."""
MAIN = 'K . H . S . H . K H K . S . H .'; FILL = 'K . S . K S . S K . S S S S S S'; HALF = 'K . . . . . H . S . . . . . H .'; RUN = 'K . K . S . K . K . K . S . K S'
REST = '- ' * 16; DRIVE = '1 . 1 1 2 . 1 1 5 . 1 1 2 . 5 2'
B = [
 ('D2', 0, 'D4 . . . . . . . A4 . . . . . . .', HALF),                 # 0  dawn
 ('D2', 0, 'A#4 . . . . . . . A4 . . . . . . .', HALF),
 ('A#1', 1, 'F4 . . . . . . . G4 . . . A4 . . .', HALF),
 ('D2', 0, REST, RUN),                                                 # 3  five engines
 ('F2', 1, 'A4 . . . C5 . . . F5 . . . . . G5 .', FILL),
 ('D2', 0, 'D5 . . D5 F5 . . . A5 . . . G5 . F5 .', MAIN),             # 5  the theme
 ('A#1', 1, 'F5 . . D5 A#4 . . . D5 . . . F5 . . .', MAIN),
 ('F2', 1, 'C5 . . C5 F5 . . . A5 . . . C6 . A5 .', MAIN),
 ('C2', 1, 'G5 . . . E5 . . . C5 . E5 . G5 . . .', FILL),
 ('G2', 0, 'A#5 . . A5 G5 . . . D5 . . . G5 . A#5 .', MAIN),           # 9
 ('A2', 1, 'A5 . . . C#5 . . . E5 . . . A5 . . .', FILL),
 ('D2', 0, 'D4 . D4 . - - F4 . D4 . - - G#4 . A4 .', MAIN),            # 11 the chase
 ('D2', 0, 'D4 . D4 . - - F4 . A4 . G#4 . F4 . D4 .', MAIN),
 ('D#2', 1, 'D#4 . D#4 . - - G4 . A#4 . - - G4 . D#4 .', MAIN),
 ('D2', 0, 'D5 . . . C5 . A4 . G#4 . . . A4 . . .', FILL),
 ('A#1', 1, 'D5 . . . . . . . C#5 . . . . . . .', HALF),               # 15 the ghost light
 ('A1', 1, 'C#5 . . . E5 . . . A4 . . . . . . .', HALF),
 ('G2', 0, 'D5 . D5 . A#4 . D5 . G5 . D5 . A#4 . G4 .', RUN),          # 17 the canyon
 ('A2', 1, 'E5 . E5 . C#5 . E5 . A5 . E5 . C#5 . A4 .', RUN),
 ('A#2', 1, 'F5 . F5 . D5 . F5 . A#5 . F5 . D5 . A#4 .', RUN),
 ('C3', 1, 'G5 . G5 . E5 . G5 . C6 . G5 . E5 . C5 .', RUN),
 ('A#1', 1, 'F5 . . . . . . . D5 . . . F5 . . .', HALF),               # 21 home
 ('C2', 1, 'G5 . . . . . . . E5 . . . G5 . . .', HALF),
 ('D2', 1, 'A5 . . . F#5 . . . D5 . . . . . . .', HALF),
 ('D2', 1, 'D5 . . . . . . . - - - - - - - -', HALF)]
SONG = (6, DRIVE, B)
ORDER = [(0, 'p'), (1, 'lp'), (2, 'lpb'), (3, 'bpd'), (4, 'lbpd'), (5, 'lbpd!'), (8, 'lbpd'),                       # prologue, title
         (5, 'lbd!'), (6, 'lbd'), (7, 'lbd'), (9, 'lbd'), (10, 'lbd'),                                               # the five
         (3, 'bd'), (11, 'lbd!'), (12, 'lbd'), (14, 'lbd'), (13, 'lbd!'), (11, 'lbd'), (14, 'lbd'),                  # tunnel, 1, 2
         (5, 'lbd!'), (6, 'lbd'), (8, 'lbd'), (9, 'lbd!'), (13, 'lbd'), (10, 'lbd'),                                 # 3, 4
         (15, 'lpb!'), (16, 'lpb'), (15, 'lpbd'), (5, 'lbd!'), (7, 'lbd'), (8, 'lbd'),                               # 5, 6
         (17, 'lbd!'), (18, 'lbd'), (19, 'lbd'), (20, 'lbd'), (0, 'p'), (4, 'pb'),                                   # 7, the core
         (21, 'lpbd!'), (22, 'lpb'), (23, 'lpb'), (5, 'lbpd!'), (6, 'lbpd'), (7, 'lbpd'), (24, 'lpb!')]               # home, the name again
