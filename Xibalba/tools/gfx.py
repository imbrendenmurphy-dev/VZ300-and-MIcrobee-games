#!/usr/bin/env python3
"""XIBALBA sprite + font compiler.
Writes build/gen/sprites.asm (pre-shifted mask/data sprites, font) and build/preview_sprites.png.
Sprite frame format (one per shift 0..3):  W (bytes), H (rows), then H*W (mask, data) pairs, row-major.
Each frame label points at 4 words: the four shift records."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import art
from PIL import Image

COL = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}
RGB = [(7, 255, 0), (255, 255, 0), (59, 8, 255), (204, 0, 59)]

def parse(txt):
    rows = [r for r in txt.strip('\n').split('\n')]
    w = max(len(r) for r in rows)
    return [r.ljust(w, '.') for r in rows]

def mirror(rows):
    return [r[::-1] for r in rows]

def shifted(rows, s):
    w = len(rows[0]); h = len(rows)
    W = (w + s + 3) // 4
    out = []
    for r in rows:
        line = '.' * s + r
        line = line.ljust(W * 4, '.')
        for b in range(W):
            m = 0; d = 0
            for p in range(4):
                ch = line[b * 4 + p]
                sh = 6 - 2 * p
                if ch == '.':
                    m |= 3 << sh
                else:
                    d |= COL[ch] << sh
            out += [m, d]
    return W, h, out

def db(bs):
    lines = []
    for i in range(0, len(bs), 16):
        lines.append('        db ' + ','.join('$%02X' % b for b in bs[i:i + 16]))
    return '\n'.join(lines)

def sprite_sets():
    sets = []
    # (name, frames, both directions, static: never drawn off a 4-pixel boundary,
    #  so only the unshifted copy is stored)
    sets.append(('hero', art.HERO, True, False))
    sets.append(('heroback', art.HERO_BACK, False, False))
    sets.append(('log', art.LOG, False, False))
    sets.append(('fire', art.FIRE, False, True))
    sets.append(('cobra', art.COBRA, True, True))
    sets.append(('croc', art.CROC, False, True))
    sets.append(('scorp', art.SCORPION, True, False))
    sets.append(('bat', art.BAT, False, False))
    sets.append(('spider', art.SPIDER, False, True))
    sets.append(('eel', art.EEL, True, False))
    sets.append(('tr', art.TREASURE, False, True))
    sets.append(('icon', art.ICONS, False, False))
    sets.append(('boulder', art.BOULDER, False, False))
    sets.append(('frog', art.FROG, False, False))
    sets.append(('drop', art.DROP, False, True))
    sets.append(('dart', art.DART, True, False))
    sets.append(('ghost', art.GHOST, False, False))
    sets.append(('stars', art.STARS, False, False))
    sets.append(('splash', art.SPLASH, False, False))
    sets.append(('fruit', art.FRUIT, False, True))
    return sets

# 3x5 font: 5 rows of 3 bits
FONT = {
'0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'],
'2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '011', '001', '111'],
'4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
'6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'],
'8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111'],
'A': ['010', '101', '111', '101', '101'], 'B': ['110', '101', '110', '101', '110'],
'C': ['011', '100', '100', '100', '011'], 'D': ['110', '101', '101', '101', '110'],
'E': ['111', '100', '110', '100', '111'], 'F': ['111', '100', '110', '100', '100'],
'G': ['011', '100', '101', '101', '011'], 'H': ['101', '101', '111', '101', '101'],
'I': ['111', '010', '010', '010', '111'], 'J': ['001', '001', '001', '101', '010'],
'K': ['101', '101', '110', '101', '101'], 'L': ['100', '100', '100', '100', '111'],
'M': ['101', '111', '111', '101', '101'], 'N': ['110', '101', '101', '101', '101'],
'O': ['010', '101', '101', '101', '010'], 'P': ['110', '101', '110', '100', '100'],
'Q': ['010', '101', '101', '110', '011'], 'R': ['110', '101', '110', '101', '101'],
'S': ['011', '100', '010', '001', '110'], 'T': ['111', '010', '010', '010', '010'],
'U': ['101', '101', '101', '101', '111'], 'V': ['101', '101', '101', '010', '010'],
'W': ['101', '101', '111', '111', '101'], 'X': ['101', '101', '010', '101', '101'],
'Y': ['101', '101', '010', '010', '010'], 'Z': ['111', '001', '010', '100', '111'],
' ': ['000'] * 5, '.': ['000', '000', '000', '000', '010'], ',': ['000', '000', '000', '010', '100'],
':': ['000', '010', '000', '010', '000'], '-': ['000', '000', '111', '000', '000'],
'!': ['010', '010', '010', '000', '010'], '?': ['111', '001', '011', '000', '010'],
"'": ['010', '010', '000', '000', '000'], '/': ['001', '001', '010', '100', '100'],
'(': ['001', '010', '010', '010', '001'], ')': ['100', '010', '010', '010', '100'],
'=': ['000', '111', '000', '111', '000'], '+': ['000', '010', '111', '010', '000'],
'#': ['010', '111', '010', '111', '101'],   # a little man (lives)
'&': ['000', '101', '111', '111', '010'],   # a heart
'$': ['000', '000', '000', '010', '000'],   # a lost one
'*': ['101', '010', '111', '010', '101'],
'%': ['111', '010', '111', '111', '111'],   # a money bag (treasures)
'<': ['001', '011', '111', '011', '001'], '>': ['100', '110', '111', '110', '100'],
}
FONT_FIRST = 32

def font_bytes():
    out = []
    for c in range(FONT_FIRST, 96):
        g = FONT.get(chr(c), ['111', '101', '101', '101', '111'])
        for r in g:
            b = 0
            for p in range(3):
                if r[p] == '1':
                    b |= 3 << (6 - 2 * p)
            out.append(b)
    return out

def main():
    gen = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
    os.makedirs(gen, exist_ok=True)
    asm = ['; generated by tools/gfx.py - do not edit']
    previews = []
    for setname, frames, both, static in sprite_sets():
        for fname, txt in frames.items():
            rows = parse(txt)
            dirs = [('r', rows)]
            if both:
                dirs.append(('l', mirror(rows)))
            for dname, rr in dirs:
                lab = 'spr_%s_%s' % (fname, dname) if both else 'spr_%s' % fname
                if static:
                    asm.append('%s: dw %s' % (lab, ','.join(['%s_s0' % lab] * 4)))
                else:
                    asm.append('%s: dw %s' % (lab, ','.join('%s_s%d' % (lab, s) for s in range(4))))
                for s in (range(1) if static else range(4)):
                    W, H, data = shifted(rr, s)
                    asm.append('%s_s%d: db %d,%d' % (lab, s, W, H))
                    asm.append(db(data))
                previews.append((lab, rr))
    asm.append('font: ; %d chars from %d, 5 rows of pixel masks' % (96 - FONT_FIRST, FONT_FIRST))
    asm.append(db(font_bytes()))
    asm.append('FONT_FIRST equ %d' % FONT_FIRST)
    open(os.path.join(gen, 'sprites.asm'), 'w').write('\n'.join(asm) + '\n')
    # preview at the VZ aspect (2 x 3), x3
    S = 3
    cols = 8
    cw, ch = 12 * 2 * S, 14 * 3 * S
    n = len(previews)
    img = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch), (59, 8, 255))
    for i, (lab, rows) in enumerate(previews):
        ox = (i % cols) * cw + 4; oy = (i // cols) * ch + 4
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c == '.':
                    continue
                for yy in range(3 * S):
                    for xx in range(2 * S):
                        img.putpixel((ox + x * 2 * S + xx, oy + y * 3 * S + yy), RGB[COL[c]])
    img.save(os.path.join(os.path.dirname(__file__), '..', 'build', 'preview_sprites.png'))
    print('sprites: %d frames' % len(previews))

if __name__ == '__main__':
    main()
