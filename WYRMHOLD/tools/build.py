#!/usr/bin/env python3
"""Builds release/WYRMHOLD.VZ and release/WYRMHLD1.DAT.

  py tools/build.py            film (tools/film/, one file per scene) + sound + kernel + player -> release/
  py tools/build.py --quick    the same, sound quantised with a narrower search (faster, a little more hiss)

The streaming kernel and the sound quantiser are VZANITY's (tools/kernel.py, tools/Quant.cs).
The file: sector 0 the magic, sectors 1-4 128 clip records of 16 bytes, then the kernel,
then the clips.  A clip is 3 sectors holding its first picture's top 44 rows, then one 7-sector
packet per picture (two TV fields, 1/25 s).
"""
import os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import kernel as K

VZ = '../../VZonPC/tools/'
KERN_ORG = 0x8A00
PSECS = 6         # the player's sectors in the DAT, after the magic: WYRMHOLD.VZ is a one-sector stub that loads them
                  # (VZDOS 2.32 misloads a file's 2nd sector on, and reports its start wrongly, more than 8 GB into a card)
VERSION = 1
K.ABASE = 0xFA7C
TOK = int(os.environ.get('TOK', 1160))
CLK = 3546894.0
SR = 62500
PACKET_S = K.PACKET / CLK
MODE = 0x08                 # hires (CG2), colour set 0: green yellow blue red
PRE_SECS = 3
NCLIPS = 128


def csum(b):
    e = d = 0
    for x in b:
        e = (e + x) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e


def sc(s):
    return [ord(c) & 63 for c in s.center(32)[:32]]


def text_inc():
    T = dict(s_title=sc('W Y R M H O L D'), s_load=sc('OPENING WYRMHLD1.DAT ...'),
             s_efile=sc("CAN'T FIND WYRMHLD1.DAT"), s_ecard=sc('THE CARD DID NOT READ WELL'),
             s_efrag=sc('FILE IN TOO MANY PIECES'), s_eold=sc('WYRMHLD1.DAT IS ANOTHER VERSION'),
             s_elost=sc('THE CARD STOPPED ANSWERING'), s_diag=sc('FAT32  SPC 0000  PIECES 0000'))
    with open('build/text.inc', 'w') as f:
        for k, v in T.items():
            f.write('%s:\n' % k)
            for i in range(0, len(v), 16):
                f.write(' db ' + ','.join(map(str, v[i:i + 16])) + '\n')


def assemble(defs):
    src = ''.join('%s equ %d\n' % kv for kv in defs.items()) + ' include "../src/player.asm"\n'
    open('build/all.asm', 'w').write(src)
    subprocess.check_call([sys.executable, VZ + 'zasm.py', 'build/all.asm', '-o', 'build/player.bin', '--sym', 'build/player.sym'],
                          stdout=subprocess.DEVNULL)
    sym = {}
    for l in open('build/player.sym'):
        p = l.split()
        if len(p) >= 2:
            try:
                sym[p[1]] = int(p[0], 16)
            except ValueError:
                pass
    return sym


def machine():
    os.makedirs('build', exist_ok=True); os.makedirs('release', exist_ok=True); text_inc()
    defs = dict(PSECS=PSECS, KERN_ORG=KERN_ORG, KERN_SECS=1, KERN_SUM=0x1234, VERSION=VERSION, NUNITS=9000, ABASE=K.ABASE)
    sym = assemble(defs)
    S = dict(STACK=sym['STACK'], ktail=sym['ktail'], KTAIL_T=sym['KTAIL_T'], slow=sym['slow'], nextk=sym['nextk'],
             SLOW_T=K.ENTRY_T + sym['SLOW_X'])
    a, b, ns = K.KINDS['HI']
    k = K.Kernel('HI', KERN_ORG, a, b, ns, S, TOK)
    code = bytes(k.code); code += bytes(-len(code) % 512)
    assert KERN_ORG + len(code) <= k.buf, 'kernel runs into its buffer'
    assert KERN_ORG + len(code) <= sym['EXT'] and sym['EXT'] + 6 * sym['MAXEXT'] <= k.buf, 'kernel, piece table and buffers overlap'
    defs.update(KERN_SECS=len(code) // 512, KERN_SUM=csum(code))
    print('kernel: %d bytes, %d sectors a packet, waits up to %d T for a sector, %d latch writes'
          % (len(k.code), k.nsec, k.tokT, len(k.lat)))
    return k, code, defs, sym


def layout(k):
    """Where each latch write and each picture byte sits in a packet."""
    L = [(i, v) for i, (c, v) in enumerate(k.layout) if c == 'L']
    D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}
    order = {w: j for j, w in enumerate(k.lat)}
    lpos = np.full(len(k.lat), -1)
    for i, w in L:
        lpos[order[w]] = i
    for a, w in k.mt.items():
        lpos[order[w]] = D[a]
    assert (lpos >= 0).all()
    bbase = K.ABASE - k.lenb
    return dict(lpos=lpos, A=np.array([D[K.ABASE + i] for i in range(k.lena)]),
                B=np.array([D[bbase + i] for i in range(k.lenb)]), N=[D[k.buf], D[k.buf + 1]])


def quantise(k, npk, pcm, quick):
    """pcm (62.5 kHz) -> -1/0/+1 at every latch write of npk packets (VZANITY's noise-shaping search)."""
    exe = os.path.abspath('build/quant.exe'); src = 'tools/Quant.cs'
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+',
                               '-platform:x64', r'-out:build\quant.exe', '-r:System.Numerics.dll', r'tools\Quant.cs'])
    lat = np.array(k.lat, np.int64)
    t = (lat[None, :] + np.arange(npk)[:, None] * K.PACKET).ravel()
    np.append(t, npk * K.PACKET).astype(np.int32).tofile('build/q_t')
    need = int(npk * PACKET_S * SR) + 200
    pcm = np.concatenate((pcm, np.zeros(max(0, need - len(pcm)))))
    pcm.astype(np.float32).tofile('build/q_in')
    subprocess.check_call([exe, 'build/q_in', 'build/q_t', 'build/q_out', '16' if quick else '64', '2500', '1.15'])
    return np.fromfile('build/q_out', np.int8).reshape(npk, len(k.lat))


def speech_check(clips):
    """warn about spoken lines that overlap each other or run past their clip's end"""
    for c in clips:
        lines = []
        for pic, fn, g in c.cues:
            if callable(fn) and 'say' in fn.__code__.co_names:
                n = len(fn()) / 62500.0 * 25
                lines.append((pic, pic + n))
        lines.sort()
        for (a0, a1), (b0, b1) in zip(lines, lines[1:]):
            if b0 < a1:
                print('WARNING %s: a line at picture %d overlaps the line at %d (until %.0f)' % (c.name, b0, a0, a1))
        for a0, a1 in lines:
            if a1 > len(c.frames) and not c.share:
                print('WARNING %s: the line at picture %d runs to %.0f, past the end (%d)' % (c.name, a0, a1, len(c.frames)))


def main():
    quick = '--quick' in sys.argv
    import film
    clips = film.make()
    film.check(clips)
    assert len(clips) <= NCLIPS, len(clips)
    speech_check(clips)
    k, code, defs, sym = machine()
    lay = layout(k)
    npk = sum(len(c.frames) for c in clips if not c.share)
    pcm = np.concatenate([c.sound(PACKET_S, SR) for c in clips if not c.share])
    print('%d clips, %d pictures, %.1f s: quantising the sound ...' % (len(clips), npk, npk * PACKET_S))
    q = quantise(k, npk, pcm, quick)
    SPK = np.array([0x00, 0x01, 0x20], np.uint8)       # level 0, +1, -1 (indexed by q % 3)
    HDR = 1 + PSECS + NCLIPS * 16 // 512               # the magic, the player, then 128 records of 16 bytes
    CT = (1 + PSECS) * 512                             # where the records start
    hdr = bytearray(HDR * 512); hdr[0:8] = b'WYRMHLD' + bytes([VERSION])
    index = {c.name: i for i, c in enumerate(clips)}
    body = bytearray()
    sec = HDR + len(code) // 512
    where = {}
    pi = 0
    for ci, c in enumerate(clips):
        if c.share:
            continue
        where[c.name] = sec
        pics = [f for f in c.frames]
        top0 = pics[0][:1408]
        body += top0 + bytes(PRE_SECS * 512 - 1408)
        for p, pic in enumerate(pics):
            d = np.zeros(k.nsec * 512, np.uint8)
            d[lay['lpos']] = MODE | SPK[q[pi] % 3]
            d[lay['B']] = np.frombuffer(pic[1408:], np.uint8)
            if p + 1 < len(pics):
                d[lay['A']] = np.frombuffer(pics[p + 1][:1408], np.uint8)
                nk = k.org
            else:
                nk = 0x8003             # the clip is over: the player decides what comes next
            d[lay['N'][0]], d[lay['N'][1]] = nk & 255, nk >> 8
            body += d.tobytes()
            pi += 1
        sec = HDR + (len(code) + len(body)) // 512
    for ci, c in enumerate(clips):
        rec = c.record(where[c.share or c.name], index)
        hdr[CT + ci * 16:CT + 16 + ci * 16] = bytes(rec)
        print('  %2d %-10s %s' % (ci, c.name, c.describe()))
    data = bytearray(bytes(hdr) + code + bytes(body))
    data += bytes(-len(data) % 2048 + 4096)
    defs['NUNITS'] = len(data) // 2048
    assemble(defs)
    player = open('build/player.bin', 'rb').read(); assert len(player) <= PSECS * 512, len(player)
    data[512:512 + len(player)] = player
    open('release/WYRMHLD1.DAT', 'wb').write(data)
    # WYRMHOLD.VZ: the one-sector stub that finds the DAT and loads the player out of it (from the silly season demo)
    msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (
        PSECS, len(player), sum(player) & 255, msg('NO WYRMHLD1.DAT'), msg('CARD READ ERROR'), msg('WRONG WYRMHLD1.DAT')))
    subprocess.check_call([sys.executable, VZ + 'zasm.py', 'src/stub.asm', '-o', 'build/stub.bin', '--sym', 'build/stub.sym'],
                          stdout=subprocess.DEVNULL)
    stub = open('build/stub.bin', 'rb').read(); assert len(stub) + 24 <= 512, len(stub)
    subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/WYRMHOLD.VZ', '0x7B00', 'WYRMHOLD'])
    print('player %d bytes in the DAT, stub %d' % (len(player), len(stub)))
    print('%.1f MB' % (len(data) / 1e6))


if __name__ == '__main__':
    main()
