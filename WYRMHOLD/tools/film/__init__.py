"""The film: every clip of every scene, in the order the file holds them.
Scene modules each have clips() -> [Clip].  Clips refer to each other by name."""
import importlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

SCENES = ['s00_title', 's01_journey', 's02_gate', 's03_hall', 's04_armoury', 's05_goblin', 's06_treasure', 's07_knight',
          's08_fountain', 's09_princess', 's10_bridge', 's11_gargoyles', 's12_wyrm', 's14_dawn', 's15_attract']


def make(only=None):
    out = []
    for name in SCENES:
        if only and not any(o.lower() in name for o in only):
            continue
        m = importlib.import_module(name)
        cl = m.clips(out) if getattr(m, 'NEEDS_FILM', False) else m.clips()
        for c in cl:
            c.paint_signs()
            print('  drew %-11s %3d pictures' % (c.name, len(c.frames)))
            out.append(c)
    parts = []
    for c in out:
        parts += split(c)
    return parts


MAXPIC = 254                    # the player counts a clip's pictures in a byte


class Part(Clip):
    """pictures a..b of a longer clip, with its sound"""
    def __init__(self, whole, a, b):
        self.__dict__.update(whole.__dict__)
        self.whole, self.a, self.b = whole, a, b
        self.frames = whole.frames[a:b]
        self.cues = []
        self._snd = None

    def _sound(self, packet_s, sr):
        x = self.whole.sound(packet_s, sr)
        i0 = int(round(self.a * packet_s * sr))
        n = int(round(len(self.frames) * packet_s * sr))
        y = x[i0:i0 + n]
        return y if len(y) == n else np.concatenate((y, np.zeros(n - len(y))))


def split(c):
    """a clip longer than MAXPIC pictures becomes NAME, NAME~2, ... played one after another.  The move window
    stays whole in the last part; a window open from the start (title, attract, prologue) is open in every part."""
    n = len(c.frames)
    if n <= MAXPIC:
        return [c]
    assert not c.share, c.name
    last = n - MAXPIC
    if c.win not in (0, 255):
        assert last <= c.win - c.lead, '%s: its window starts too early to split' % c.name
        last = max(last, min(c.win - c.lead - 8, n - 60))           # (a longer last part: no cut just before the warning)
        last = max(last, n - MAXPIC)
    k = -(-last // MAXPIC)                                          # parts before the last
    cuts = [round(last * q / k) for q in range(k + 1)] + [n] if last else [0, n]
    ps = []
    for q in range(len(cuts) - 1):
        pt = Part(c, cuts[q], cuts[q + 1])
        if q:
            pt.name = '%s~%d' % (c.name, q + 1)
            pt.flags, pt.give, pt.test, pt.alt = 0, 0, 0, None
        lastp = q == len(cuts) - 2
        if c.win == 0:
            assert c.wend == 255, c.name
        elif c.win != 255:
            if lastp:
                pt.win = c.win - cuts[q]
                pt.wend = 255 if c.wend == 255 else c.wend - cuts[q]
            else:
                pt.win, pt.wend = 255, 255
        ps.append(pt)
    for q in range(len(ps) - 1):
        ps[q].miss = ps[q + 1].name
    return ps


def check(clips):
    """every clip named in a record exists; the title comes first"""
    names = {c.name for c in clips}
    assert clips[0].name == 'TITLE'
    for c in clips:
        for n in list(c.moves.values()) + [c.wrong, c.miss, c.alt, c.share]:
            if n not in (None, DEATH, IGN):
                assert n in names, '%s refers to %s' % (c.name, n)
