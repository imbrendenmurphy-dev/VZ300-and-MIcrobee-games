"""V-MAX's tunes -> build/songs.inc, for the player in src/fe.asm.  Original music.
A bar is 16 steps.  Lead: a note, '.' holds the last one, '-' leaves the voice to the chord's arpeggio.
Drums: K kick, S snare, H hat.  Bass: 1 root, 2 its octave, 5 its fifth."""
LOOPT = 128                                         # T states round the loop (125), with the pause each field shared out
LOW = 38                                            # a note byte is its MIDI number - 38; 0 rest, 1 hold
def midi(n): return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('#') + 12 * (int(n[-1]) + 1)
def lead(s):
    v = [1 if c == '.' else 0 if c == '-' else midi(c) - LOW for c in s.split()]; assert len(v) == 16, (len(v), s); return v
REST = '- ' * 16
MAIN = 'K . H . S . H . K . H K S . H .'; FILL = 'K . H . S . H S K . S . S S S S'; HALF = 'K . . . . . H . S . . . . . H .'; SOFT = 'K . . . H . . . S . . . H . . .'
DRIVE = '1 . 1 2 . 1 2 . 1 . 1 2 . 1 5 2'; WALK = '1 . . . 2 . . . 5 . . . 2 . . .'; STAB = '1 . . 1 . . 1 . 1 . . 1 . 2 1 .'
SONGS = {
 'title': (6, DRIVE, [
  ('A2', 0, 'E5 . . . D5 . C5 . A4 . . . C5 . D5 .', MAIN), ('F2', 1, 'C5 . . . A4 . . . - - - - A4 . C5 .', MAIN),
  ('C3', 1, 'G4 . . . C5 . . . E5 . . . D5 . C5 .', MAIN), ('G2', 1, 'D5 . . . . . . . - - - - B4 . D5 .', FILL),
  ('A2', 0, 'E5 . . . D5 . C5 . A5 . . . G5 . E5 .', MAIN), ('F2', 1, 'F5 . . . E5 . C5 . A4 . . . - - - -', MAIN),
  ('D3', 0, 'D5 . F5 . A5 . . . G5 . F5 . E5 . D5 .', MAIN), ('E2', 1, 'E5 . . . G#4 . . . B4 . . . E5 . . .', FILL),
  ('F2', 1, REST, HALF), ('G2', 1, REST, HALF), ('A2', 0, REST, MAIN), ('C3', 1, REST, FILL),
  ('F2', 1, 'A5 . . G5 . . F5 . . . E5 . F5 . . .', MAIN), ('G2', 1, 'G5 . . F5 . . D5 . . . B4 . D5 . . .', MAIN),
  ('A2', 0, 'E5 . . . . . . . C5 . D5 . E5 . G5 .', MAIN), ('A2', 0, 'A5 . . . . . . . - - - - - - - -', FILL)]),
 'stand': (8, WALK, [
  ('F2', 1, 'A4 . . . C5 . . . F5 . . . E5 . C5 .', SOFT), ('G2', 1, 'D5 . . . . . B4 . G4 . . . - - - -', SOFT),
  ('E2', 0, 'G4 . . . B4 . . . E5 . . . D5 . B4 .', SOFT), ('A2', 0, 'C5 . . . . . A4 . - - - - - - - -', SOFT),
  ('F2', 1, 'A4 . C5 . F5 . . . A5 . . . G5 . F5 .', SOFT), ('G2', 1, 'G5 . . . D5 . . . B4 . . . D5 . . .', SOFT),
  ('C3', 1, 'E5 . . . . . D5 . C5 . . . G4 . . .', SOFT), ('C3', 1, 'C5 . . . . . . . - - - - - - - -', SOFT)]),
 'win': (6, STAB, [
  ('C3', 1, 'G4 . G4 G4 C5 . . . E5 . . C5 G5 . . .', MAIN), ('F2', 1, 'A5 . . . G5 . F5 . A5 . . . . . . .', MAIN),
  ('G2', 1, 'B5 . . A5 . . G5 . D5 . . . G5 . . .', MAIN), ('C3', 1, 'E5 . . . G5 . . . C6 . . . . . . .', FILL),
  ('A2', 0, 'C6 . . B5 . . A5 . E5 . . . A5 . . .', MAIN), ('F2', 1, 'A5 . . G5 . . F5 . C5 . . . F5 . . .', MAIN),
  ('G2', 1, 'D5 . G5 . B5 . . . A5 . . . G5 . . .', FILL), ('C3', 1, 'G5 . . . E5 . . . C5 . . . - - - -', MAIN)])}

def step(m): return round(440 * 2 ** ((m - 69) / 12) * 65536 * LOOPT / 3546900)
def write(fn):
    f = open(fn, 'w'); db = lambda v: ' db ' + ','.join(map(str, v)) + '\n'; pats = {}
    def pat(kind, v):
        k = (kind, tuple(v)); pats.setdefault(k, '%s%d' % (kind, len(pats))); return pats[k]
    for n, (tempo, bass, bars) in SONGS.items():
        b = [{'.': 0, '1': 1, '2': 2, '5': 3}[c] for c in bass.split()]; assert len(b) == 16
        f.write('song_%s: db %d\n dw %s\nbars_%s:\n' % (n, tempo, pat('bass', b), n))
        for root, major, ld, dr in bars:
            d = [{'.': 0, 'K': 1, 'S': 2, 'H': 3}[c] for c in dr.split()]; assert len(d) == 16
            f.write(' db %d,%d\n dw %s,%s\n' % (midi(root) - LOW, major, pat('lead', lead(ld)), pat('drum', d)))
        f.write(' db 0\n dw bars_%s\n' % n)
    for (k, v), n in pats.items(): f.write(n + ':' + db(v))
    f.write('notes: dw ' + ','.join(str(step(LOW + i)) for i in range(0, 60)) + '\n')
