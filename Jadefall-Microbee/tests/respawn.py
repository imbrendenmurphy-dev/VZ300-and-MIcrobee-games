"""respawn.py - go through every exit of every room, then idle: no respawn loops.

Kit's respawn point is where he came into a room - or, arriving in the air or
the water, where he first lands; die before landing and it's the last room's.
For every exit (the arrivals tools/entries.py works out: each standable row of
a side exit, each column of a ladder or a hole up or down) this:
  1. respawns Kit at a safe spot in the room he leaves (the respawn path),
  2. puts him at that edge (falling, over a hole) and lets the game's own
     do_exit take him through,
  3. runs about 4 s with no input (a new region's title card first).
It fails on a crash, two or more deaths (a respawn loop), or Kit still in the
air at the end.  One death (a creature reaching an idle Kit) is a warning.
Journal pages are marked found first so their pages don't pause the run.

  py tests/respawn.py            (about 15 ubemu runs)
"""
import os, sys, subprocess, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import reach

import ube
PF_ROWS = 56
ST = {0: 'ground', 1: 'air', 2: 'climb', 3: 'rope', 4: 'swim', 5: 'dead'}


def safe_spot(r):
    g = reach.grid(r, set())
    spots = [(x, y) for y in range(13) for x in range(32)
             if reach.standable(g, r, x, y) and r.map[y + 1][x] != 'C']
    x, y = sorted(spots, key=lambda p: (abs(p[0] - 10), -p[1]))[0]
    return x * 4 + 2, y * 4 + 4


def exits(rooms):
    """(src, dst, dir 1-4, x, y, state) for every way through every exit"""
    out = []
    for rid, r in sorted(rooms.items()):
        g = reach.grid(r, set())
        for d, nid in enumerate(r.exits):
            if not nid or nid not in rooms: continue
            if d in (0, 1):
                ex = 0 if d == 0 else 31
                for cy in range(13):
                    if reach.standable(g, r, ex, cy):
                        out.append((rid, nid, d + 1, 2 if d == 0 else 125, cy * 4 + 4, 0, 'row %d' % cy))
            else:
                row = 0 if d == 2 else 13
                for cx in range(32):
                    c = r.map[row][cx]
                    if c in reach.CLIMB:
                        out.append((rid, nid, d + 1, cx * 4 + 2, 3 if d == 2 else PF_ROWS - 1, 2, 'ladder col %d' % cx))
                    elif d == 3 and c not in reach.SOLID and c not in reach.STAND:
                        out.append((rid, nid, d + 1, cx * 4 + 2, PF_ROWS - 1, 1, 'hole col %d' % cx))
    return out


def main():
    rooms = reach.load()
    cases = exits(rooms)
    fails = []; warns = []
    BATCH = 10
    for i in range(0, len(cases), BATCH):
        chunk = cases[i:i + BATCH]
        cmd = ['crash']
        cmd += ['poke flags+12 240'] + ['poke flags+%d 255' % k for k in range(13, 32)]
        for (src, dst, d, x, y, st, why) in chunk:
            sx, sy = safe_spot(rooms[src])
            cmd += ['poke deaths 0', 'poke rs_room %d' % src, 'poke rs_x+1 %d' % sx, 'poke rs_y+1 %d' % sy,
                    'poke rs_state 0', 'poke respawn 1', 'frames 120',
                    'poke p_x+1 %d' % x, 'poke p_y+1 %d' % y, 'poke p_state %d' % st, 'poke p_on 0',
                    'poke exit_dir %d' % d, 'frames 250',
                    'peek cur_room 1', 'peek deaths 1', 'peek p_state 1', 'peek rs_room 1']
        txt = ube.go(chr(10).join(cmd))
        vals = [int(v, 16) for v in re.findall(r'^(?:block \d+|\S+) [0-9A-F]{4}: ([0-9A-F]{2})$', txt, re.M)]
        if 'CRASH' in txt:
            print('CRASH in batch', i, txt[-600:]); fails.append(('crash', chunk[0])); continue
        for k, (src, dst, d, x, y, st, why) in enumerate(chunk):
            v = vals[k * 4:k * 4 + 4]
            if len(v) < 4:
                print('missing output', src, dst, why); fails.append((src, dst, why)); continue
            room, deaths, pst, rsr = v
            bad = []
            if deaths >= 2: bad.append('respawn loop: %d deaths' % deaths)
            if pst == 1: bad.append('still in the air')
            warn = deaths == 1 and not bad
            tag = ('FAIL ' + ', '.join(bad)) if bad else ('warn: one death, respawned in %d' % rsr if warn else 'ok')
            print('%2d -> %2d %s %-14s ends in %2d %-6s  %s' % (src, dst, 'LRUD'[d - 1], why, room,
                                                             ST.get(pst, pst), tag))
            if bad: fails.append((src, dst, 'LRUD'[d - 1], why, bad))
            if warn: warns.append((src, dst, 'LRUD'[d - 1], why))
    print('%d ways through %d exits: %d problems, %d single deaths' %
          (len(cases), len({(c[0], c[2]) for c in cases}), len(fails), len(warns)))
    for f in fails: print('  FAIL', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
