"""Where everything is.  Places 0 to 24; the area one lands in is the same number, from 2 on one more (2 is the cave on Gull Rock).   x east, y north, half metres"""
QUIET, WHALE = 17, 23
#          area      name on the panel  col row  out of line   which way one sails off (0 north, 64 east)
PLACES = [('callow', 'CALLOW', 1, 1, -110, 20, 60), ('gull', 'GULL ROCK', 2, 1, 150, -60, 200), ('tom', 'OLD TOM', 1, 2, 60, 80, 60), ('post', 'LAST POST', 3, 2, -40, 90, 200), ('brothers', 'BROTHERS', 2, 3, 40, 60, 120),
          ('tamber', 'TAMBER', 3, 1, 90, -20, 30), ('whistle', 'WHISTLE', 0, 2, 40, 0, 70), ('gloam', 'GLOAM', 1, 4, -40, 20, 90), ('perpetua', 'PERPETUA', 4, 3, 30, 30, 190), ('cinder', 'CINDER', 3, 4, 0, 60, 160),
          ('tooth', 'THE TOOTH', 0, 1, -40, -80, 30), ('little', "LIL' CALLOW", 1, 0, -60, 60, 40), ('choir', 'THE CHOIR', 0, 3, -20, 60, 80), ('salt', 'SALT CELLAR', 3, 3, 40, -30, 220), ('marigold', 'MARIGOLD', 4, 2, 60, -40, 200),
          ('bazaar', 'THE BAZAAR', 2, 2, 30, 50, 100), ('sieve', 'THE SIEVE', 4, 1, 60, -40, 210), ('quiet', 'THE QUIET', 2, 4, 30, 80, 130), ('pear', 'PEAR ISLAND', 1, 3, 60, -40, 50), ('goat', 'ONE GOAT', 3, 0, 60, 20, 10),
          ('school', 'THE SCHOOL', 2, 0, 40, -40, 20), ('bell', 'THE BELL', 4, 4, 40, 40, 170), ('end', "WORLD'S END", 4, 0, 90, -80, 230), ('whale', 'BIG BLUE', 0, 0, -20, -40, 30), ('door', 'THE DOOR', 0, 4, -40, 40, 100)]
AT = [(800 + 1200 * c + dx, 800 + 1200 * r + dy) for _, _, c, r, dx, dy, _ in PLACES]
MID, EDGE = 3200, 3950                      # further out than that one is turned round
NO = {p[0]: i for i, p in enumerate(PLACES)}
# where the bird leads: the first whose flag (tools/story.py) is not up yet
STORY = [('LENS', 'gull'), ('LIT', 'callow'), ('MAP', 'callow'), ('ROD', 'callow'), ('ASKED', 'post'), ('PEN', 'brothers'), ('LETTER', 'post'), ('TOM', 'tom'), ('M1', 'tamber'), ('M2', 'whistle'), ('M3', 'gloam'), ('M4', 'perpetua'), ('M5', 'cinder')]
