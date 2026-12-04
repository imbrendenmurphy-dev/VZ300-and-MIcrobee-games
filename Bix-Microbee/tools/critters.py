"""The enemies drawn for the Microbee: 16 x 20 pixels, one ink ('#' lit, 'o'
dark, '.' clear; they face right). They take the place of the VZ's 8 x 8 ones
of the same name. And `lit`: the VZ art of the worlds whose bodies are blue
(3 and 4; sprite_from takes blue for dark, and only scraps of them showed)."""
import numpy as np
from gfx import chars, epx


def pad(rows, up=0):
    rows = ['.' * 16] * up + rows
    assert len(rows) <= 20 and all(len(r) == 16 for r in rows), [(r, len(r)) for r in rows if len(r) != 16]
    return rows + ['.' * 16] * (20 - len(rows))


LEGS1 = [".....#.#.#.#....", "....#..#.#..#...", "...#...#.#...#..", "...#..#...#..#..", "..##..#...#..##."]
LEGS2 = [".....#.#.#.#....", ".....#.#..#.#...", "....#..#...#.#..", "....#.#....#..#.", "...##.#....#..##"]
ANT = [                         # a bull ant: striped tail, waist, big head and jaws
    ".............#.#",
    "............#.#.",
    "..###......###..",
    ".#####.##.#####.",
    "#o#o#####.##o##.",
    "#o#o############",
    "#o#o#######.###.",
    ".#####.###..#.##",
    "..###.#####..##.",
]
MAG1 = [                        # a magpie, wings up: white, with black patches inside
    "..##............",        # (black at the edge is lost against the night),
    "..###...........",        # a long sharp beak
    "..####..........",
    "..#####.........",
    "...#####........",
    "...#######......",
    "....###o###.....",
    "....##ooo#####..",
    ".....#ooo######.",
    "##....#oo###o###",
    "####.###########",
    "#oo###########..",
    ".####ooo#####...",
    "....########....",
    ".......#..#.....",
    ".......##.##....",
]
MAG2 = [                        # and in the stoop
    "..........####..",
    "##.......######.",
    "####....####o###",
    "#oo#############",
    ".#############..",
    "...##ooo#####...",
    "...##ooo####....",
    "...###o####.....",
    "..#######.......",
    "..######........",
    "..####..........",
    "..###...........",
    "..#.............",
]
BAT1 = [
    "#..............#",
    "##...#....#...##",
    "###..##..##..###",
    "####.######.####",
    "#####o####o#####",
    "################",
    ".##############.",
    "..##.######.##..",
    "......#oo#......",
    "......#..#......",
]
BAT2 = [
    ".....#....#.....",
    ".....##..##.....",
    ".....######.....",
    "...###o##o###...",
    ".##############.",
    "################",
    "####.######.####",
    "###..##..##..###",
    "##....#..#....##",
    "#..............#",
]


def galah(rows):                # world 4's bird: no black, a short beak
    eye = next(k for k, a in enumerate(rows) if a.rfind('o') >= 12)
    r = [a.replace('o', '#') for a in rows]
    r[eye] = r[eye][:rows[eye].rindex('o')] + 'o#' + '.' * (14 - rows[eye].rindex('o'))
    r[eye + 1] = r[eye + 1][:15] + '.'
    return r


NATIVE = {
    'e1_ant1': pad(ANT + LEGS1, 6), 'e1_ant2': pad(ANT + LEGS2, 6),
    'e1_mag1': pad(MAG1), 'e1_mag2': pad(MAG2, 5),
    'e2_mag1': pad(BAT1, 2), 'e2_mag2': pad(BAT2, 4),
    'e5_mag1': pad(BAT1, 2), 'e5_mag2': pad(BAT2, 4),
    'e4_mag1': pad(galah(MAG1)), 'e4_mag2': pad(galah(MAG2), 5),
}


def native(name):
    a = chars(NATIVE[name])
    return a == '#', a == 'o'


def lit(rows, dark='yr', void='.', small=99):
    """(ink, cut): everything is lit but the `dark` colours where they are
    inside the body (eyes, mouths, grilles); at its edge they are lit too, and
    so are patches of more than `small` VZ pixels (a wing)"""
    c = chars(rows)
    h, w = c.shape
    p = np.full((h + 2, w + 2), void)
    p[1:-1, 1:-1] = c
    size = {}
    for y in range(h):
        for x in range(w):
            if (y, x) in size or c[y, x] not in dark:
                continue
            patch, todo = {(y, x)}, [(y, x)]
            while todo:
                a, b = todo.pop()
                for q in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)):
                    if 0 <= q[0] < h and 0 <= q[1] < w and q not in patch and c[q] == c[y, x]:
                        patch.add(q); todo.append(q)
            size.update((q, len(patch)) for q in patch)
    c = c.copy()
    for y in range(h):
        for x in range(w):
            n = (p[y, x + 1], p[y + 2, x + 1], p[y + 1, x], p[y + 1, x + 2])
            if c[y, x] != void:
                c[y, x] = 'o' if c[y, x] in dark and void not in n and size[y, x] <= small else '#'
    a = epx(c, void)
    return a == '#', a == 'o'
