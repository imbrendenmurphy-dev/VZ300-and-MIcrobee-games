#!/usr/bin/env python3
"""Builds release/FOX5.VZ and release/FOX5FILM.DAT, the teaser.     py build.py [--quick]   (--quick: hissier sound, faster)

The player is WYRMHOLD's (src/), on VZANITY's cycle-exact streaming kernel (tools/kernel.py).
The colour set goes out with every latch byte, so each row of a picture has its own: 8 colours in cutscenes.
File: magic, player, 128 clip records, kernel, clips.  A clip: 3 sectors (first picture's top 44 rows) + 7 a picture.
"""
import os, sys, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import kernel as K, film
from r3d import pack
VZ = '../VZonPC/tools/'; KERN_ORG = 0x8A00; PSECS = 6; VERSION = 1; K.ABASE = 0xFA7C; TOK = 1160; NCLIPS = 128; SR = 62500; PIC = K.PACKET / 3546894.0
UP, DOWN, LEFT, RIGHT, FIRE = range(5); IGN = 254


def csum(b):
    e = d = 0
    for x in b: e = (e + x) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e


def text_inc():
    T = dict(s_title='FOX FORCE FIVE', s_load='OPENING FOX5FILM.DAT ...', s_efile="CAN'T FIND FOX5FILM.DAT", s_ecard='THE CARD DID NOT READ WELL', s_efrag='FILE IN TOO MANY PIECES',
             s_eold='FOX5FILM.DAT IS ANOTHER VERSION', s_elost='THE CARD STOPPED ANSWERING', s_diag='FAT32  SPC 0000  PIECES 0000')
    with open('build/text.inc', 'w') as f:
        for k, v in T.items(): f.write('%s:\n db %s\n' % (k, ','.join(str(ord(c) & 63) for c in v.center(32)[:32])))


def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=subprocess.DEVNULL); sym = {}
    for l in open('build/%s.sym' % out):
        p = l.split()
        if len(p) >= 2:
            try: sym[p[1]] = int(p[0], 16)
            except ValueError: pass
    return sym


def assemble(defs): open('build/all.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in defs.items()) + ' include "../src/player.asm"\n'); return zasm('build/all.asm', 'player')


def soundtrack(k, n, beam):
    """-1/0/+1 at every latch write: made for the speaker (tools/native.py).  Only the spoken lines are rounded to three levels"""
    import native, fizz
    exe = os.path.abspath('build/quant.exe'); os.makedirs('build/q', exist_ok=True)
    if not os.path.exists(exe): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-platform:x64', r'-out:build\quant.exe', '-r:System.Numerics.dll', r'tools\Quant.cs'])
    T = (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET).ravel(); end = n * K.PACKET; t = T / 3546894.0; gap = np.diff(np.append(T, end)) / 3546894.0
    q = native.render(t + gap / 2); sp = native.speech()
    def one(c):
        a, b, y = c; i, j = np.searchsorted(t, (a, b)); tt = (T[i:j + 1] - T[i]).astype(np.int32); x = np.append(y, np.zeros(400)).astype(np.float32); fn = 'build/q/' + hashlib.md5(tt.tobytes() + x.tobytes() + beam.encode()).hexdigest()[:16]
        if not os.path.exists(fn): tt.tofile(fn + '_t'); x.tofile(fn + '_i'); subprocess.check_call([exe, fn + '_i', fn + '_t', fn + '_o', beam, '2500', '1', '8', '1'], stdout=subprocess.DEVNULL); os.remove(fn + '_t'); os.remove(fn + '_i'); os.replace(fn + '_o', fn)
        r = np.fromfile(fn, np.int8); ex = np.array([np.abs(y[max(0, int((v - t[i]) * SR) - 700):int((v - t[i]) * SR) + 700]).max(initial=0) for v in t[i:j]]); return i, j, np.where(ex < .05, 0, r)      # true silence between words
    with ThreadPoolExecutor(4) as e:
        for i, j, r in e.map(one, sp): q[i:j] = r
    e = end / 3546894.0; g = (np.arange(int(e * fizz.R)) + .5) / fizz.R; s = fizz.seconds(fizz.played(q, t, e), native.render(g)); d = s[:, 0] - s[:, 1]
    d = np.array([v for i, v in enumerate(d) if not any(a < i + 1 and b > i for a, b, _ in sp)]); print('  sound over fizz: %.0f dB, worst second %.0f (outside the %d spoken lines, %.1f s)' % (np.median(d), d.min(), len(sp), sum(b - a for a, b, _ in sp)))
    assert np.median(d) > 12 and d.min() > 9, 'the film would sound scratchy: see tools/native.py'
    return q.reshape(n, len(k.lat))


def main():
    beam = '16' if '--quick' in sys.argv else '64'
    for d in ('build', 'release'): os.makedirs(d, exist_ok=True)
    with ThreadPoolExecutor(1) as e:
        shots = e.submit(film.full).result()
    pics, css, at = [], [], {}
    for m, n in film.LIST: at[m] = len(pics); pics += [pack(a) for a, _ in shots[m]]; css += [c for _, c in shots[m]]
    css = np.array(css); text_inc()
    defs = dict(PSECS=PSECS, KERN_ORG=KERN_ORG, KERN_SECS=1, KERN_SUM=0x1234, VERSION=VERSION, NUNITS=9000, ABASE=K.ABASE); sym = assemble(defs)
    S = dict(STACK=sym['STACK'], ktail=sym['ktail'], KTAIL_T=sym['KTAIL_T'], slow=sym['slow'], nextk=sym['nextk'], SLOW_T=K.ENTRY_T + sym['SLOW_X']); a, b, ns = K.KINDS['HI']
    k = K.Kernel('HI', KERN_ORG, a, b, ns, S, TOK); code = bytes(k.code); code += bytes(-len(code) % 512)
    assert KERN_ORG + len(code) <= sym['EXT'] and sym['EXT'] + 6 * sym['MAXEXT'] <= k.buf; defs.update(KERN_SECS=len(code) // 512, KERN_SUM=csum(code))
    L = [(i, v) for i, (c, v) in enumerate(k.layout) if c == 'L']; D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {w: j for j, w in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, w in L: lpos[order[w]] = i
    for ad, w in k.mt.items(): lpos[order[w]] = D[ad]
    assert (lpos >= 0).all(); bb = K.ABASE - k.lenb; PA = np.array([D[K.ABASE + i] for i in range(k.lena)]); PB = np.array([D[bb + i] for i in range(k.lenb)]); PN = [D[k.buf], D[k.buf + 1]]
    ln = (np.array(k.lat) - 22) // K.LINE; f1 = ln >= K.FL; row = np.clip((ln % K.FL - K.PIC) // 3, 0, 63); old = ~f1 & (row >= 44)        # the bottom 20 rows change a field later
    q = soundtrack(k, len(pics), beam); SPK = np.array([0x00, 0x01, 0x20], np.uint8)
    N = dict(film.LIST); st = [('S1', 'tunnel', 's1'), ('S2', 's2'), ('S3', 's3'), ('S4', 's4'), ('S5', 's5'), ('S6', 's6'), ('S7', 's7', 'core', 'escape')]
    clips = [('FILM', 0, len(pics), [IGN, IGN, 7, 1, 1], 0)] + [(c[0], at[c[1]], sum(N[m] for m in c[1:]), [IGN, IGN, i, (i + 2) % 8, 0], i + 1) for i, c in enumerate(st)]
    HDR = 1 + PSECS + NCLIPS * 16 // 512; hdr = bytearray(HDR * 512); hdr[:8] = b'FOXFIVE' + bytes([VERSION]); body = bytearray(); sec = HDR + len(code) // 512
    for ci, (name, p0, n, mv, miss) in enumerate(clips):
        hdr[(1 + PSECS) * 512 + ci * 16:][:0] = b''; r = [sec & 255, sec >> 8 & 255, sec >> 16, 10, 255, 0, 0, 0, 0] + mv + [miss, 0]; o = (1 + PSECS) * 512 + ci * 16; hdr[o:o + 16] = bytes(r)
        body += pics[p0][:1408] + bytes(128)
        for p in range(p0, p0 + n):
            d = np.zeros(k.nsec * 512, np.uint8); c = np.where(old, css[max(p0, p - 1)][row], css[p][row]); d[lpos] = 0x08 | c << 4 | SPK[q[p] % 3]; d[PB] = np.frombuffer(pics[p][1408:], np.uint8)
            if p + 1 < p0 + n: d[PA] = np.frombuffer(pics[p + 1][:1408], np.uint8); nk = k.org
            else: nk = 0x8003
            d[PN[0]], d[PN[1]] = nk & 255, nk >> 8; body += d.tobytes()
        sec = HDR + (len(code) + len(body)) // 512; print('  %d %-5s %4d pictures %5.1f s' % (ci, name, n, n * PIC))
    data = bytearray(bytes(hdr) + code + bytes(body)); data += bytes(-len(data) % 2048 + 4096); defs['NUNITS'] = len(data) // 2048; assemble(defs)
    pl = open('build/player.bin', 'rb').read(); assert len(pl) <= PSECS * 512; data[512:512 + len(pl)] = pl; open('release/FOX5FILM.DAT', 'wb').write(data)
    msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (PSECS, len(pl), sum(pl) & 255, msg('NO FOX5FILM.DAT'), msg('CARD READ ERROR'), msg('WRONG FOX5FILM.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512
    subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/FOX5.VZ', '0x7B00', 'FOXFIVE']); print('FOX5FILM.DAT %.1f MB' % (len(data) / 1e6))


if __name__ == '__main__': main()
