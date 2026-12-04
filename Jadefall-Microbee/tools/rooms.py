import re
AUTOFLAG=100
OBJ = {'rope': 1, 'vine': 2, 'snake': 3, 'croc': 4, 'bat': 5, 'spider': 6, 'scorpion': 7,
       'monkey': 8, 'fish': 9, 'platform': 10, 'item': 11, 'camp': 12, 'lever': 13, 'gate': 14,
       'sign': 15, 'stalactite': 16, 'boulder': 17, 'dart': 18, 'bird': 19, 'firefly': 20,
       'drip': 21, 'plate': 22, 'statue': 23, 'door': 24, 'water': 25, 'engine': 26, 'hook': 27,
       'serpent': 28, 'trigger': 29, 'nut': 30, 'cart': 10}
ITEMS = {'idol': 1, 'gem': 2, 'mask': 3, 'stone': 4, 'page': 5, 'lantern': 6, 'grapnel': 7,
         'boots': 8, 'key': 9, 'coin': 10}
STYLE_CSS = {'jungle': (0, 0), 'cave': (0, 0), 'temple': (1, 1), 'mine': (0, 0)}


class Room:
    pass


def parse(path):
    reg = {'rooms': []}
    cur = None; inmap = False
    for raw in open(path, encoding='utf-8'):
        ln = raw.rstrip('\n')
        s = ln.split(';')[0].rstrip() if not inmap else ln.rstrip()
        if inmap:
            if s.strip() == '':
                continue
            cur.map.append(s.strip())
            if len(cur.map) == 14:
                inmap = False
            continue
        if not s.strip():
            continue
        t = s.split()
        k = t[0]
        if k == 'region':
            reg['id'] = int(t[1]); reg['style'] = t[2]
            reg['name'] = re.search(r'"(.*)"', s).group(1)
        elif k == 'music':
            reg['music'] = int(t[1])
        elif k == 'room':
            cur = Room(); cur.id = int(t[1]); cur.name = re.search(r'"(.*)"', s).group(1)
            m = re.search(r'pos\s+(-?\d+)\s+(-?\d+)', s)
            cur.pos = (int(m.group(1)), int(m.group(2)))
            cur.exits = [0, 0, 0, 0]; cur.sky = 0; cur.bdoff = 0; cur.flags = 0
            cur.music = reg.get('music', 0); cur.objs = []; cur.map = []; cur.css = None
            reg['rooms'].append(cur)
        elif k == 'exits':
            cur.exits = [int(v) for v in t[1:5]]
        elif k == 'sky':
            cur.sky = int(t[1])
        elif k == 'bdoff':
            cur.bdoff = int(t[1])
        elif k == 'dark':
            cur.flags |= 1
        elif k == 'music':
            cur.music = int(t[1])
        elif k == 'map':
            inmap = True
        elif k == 'obj':
            cur.objs.append(t[1:])
        elif k == 'end':
            pass
        else:
            raise SyntaxError('%s: %s' % (path, s))
    for r in reg['rooms']:
        assert len(r.map) == 14 and all(len(x) == 32 for x in r.map), 'room %d map size' % r.id
    return reg


def obj_bytes(o, room):
    kind = o[0]; typ = OBJ[kind]
    args = o[1:]
    flag = 0
    if 'flag' in args:
        i = args.index('flag'); flag = int(args[i + 1]); args = args[:i] + args[i + 2:]
    if kind == 'item' and flag == 0:
        global AUTOFLAG
        flag = AUTOFLAG; AUTOFLAG += 1
        assert AUTOFLAG < 256, 'out of item flags'
    if kind == 'cart':                   # a mine cart: a moving platform drawn as a cart
        typ = OBJ['platform']
    if kind == 'item':
        a = ITEMS[args[0]]; x, y = int(args[1]), int(args[2]); b = int(args[3]) if len(args) > 3 else 0
    else:
        vals = [int(v) for v in args] + [0, 0, 0, 0]
        x, y, a, b = vals[:4]
    assert 0 <= x < 256 and 0 <= y < 256, (room.id, o)
    if kind == 'cart': b |= 0x40
    return bytes([typ, x & 255, y & 255, a & 255, b & 255, flag])


