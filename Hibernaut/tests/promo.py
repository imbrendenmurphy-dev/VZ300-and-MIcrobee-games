"""Films the game for the showcase (tools/promo.py picks from it).   py tests/promo.py [JOB ...]  -> build/promo/JOB.vid
rec: from switching on, untouched, with the VZ's borders and its speaker; q0 ... q5: the whole quest with the creatures in, by the test bot with keys alone; f0 ... f5: the six guardians, shot; c0 ... c5: calmed; pages: map, whole ark, what we carry, travelling;
run cold curl hearth picks swim line cradle: footage.py's short scenes"""
import sys, os, subprocess; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tests', 'tools']; P = 'build/promo/'; os.makedirs(P, exist_ok=True)
SHORT = ['run', 'cold', 'curl', 'hearth', 'picks', 'swim', 'line', 'cradle']; JOBS = ['rec', *('q%d' % i for i in range(6)), *('f%d' % i for i in range(6)), *('c%d' % i for i in range(6)), 'pages', *SHORT]
def job(n):
    vid = os.path.abspath(P + n + '.vid')
    if n == 'rec':
        a = ['joyif split', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sdsave off', 'sdstrict on', 'sd release', 'sym build/main.sym', 'vz release/HIBERNAU.VZ', 'wav %srec.wav' % P, 'video %srec.vid border' % P, 'until films_go 3000', 'frames 11050', 'tap S 6', 'frames 900', 'tap S 6', 'frames 250', 'videoend', 'wavend', 'sdhits']
        open(P + 'rec.txt', 'w').write('\n'.join(a) + '\n'); print(subprocess.run(['../VZonPC/vzemu.exe', P + 'rec.txt'], capture_output=True, text=True).stdout[-300:]); return
    import ride
    class Z(ride.VZ):
        on_ = False; t = 0
        def roll(z):
            if not z.on_: z.on_ = True; z('video ' + vid)
        def say(z, t): z.roll(); super().say(t)
        def end(z): z('videoend'); return super().end()
        def press(z, h):
            z.t += 1
            if n[0] in 'fc' and z.t == 14: z.roll()
            return super().press(h)
    if n in SHORT:
        import footage; os.makedirs('build/foot', exist_ok=True); footage.pack = lambda m: os.replace('build/foot/%s.raw' % m, vid); footage.film(n)
    elif n[0] == 'q' : import quest; quest.VZ = Z; quest.part(int(n[1]), quest.ways()[os.environ.get('WAY', 'short')])
    elif n == 'pages':
        from ride import REG, U, D, L, R_, F; from travel import CR, book; z = Z((), 'pages'); z.begin((2, 150, 86), 0b0111, 1023, life=9); z.poke(shown_g=255, goto=0); z.many(['poke visited+%d 255' % i for i in range(48)]); book(z, CR); z.on(); z.on(); z.roll()
        def k(h, w=60): z.tap(h, 5); z('frames %d' % w)
        k(64, 90); k(R_); k(R_); k(U, 150); k(U, 60); k(D, 120); [k(R_, 130) for _ in range(12)]; k(U, 60); k(F, 90); k(R_); k(R_); k(R_); k(F, 150); z.end(); z.p.kill(); z.pilot.p.kill()
    else: import fights; fights.VZ = Z; fights.fight(int(n[1]), 'gun' if n[0] == 'f' else 'calm', [])
if __name__ == '__main__':
    if sys.argv[1:2] == ['-']: job(sys.argv[2]); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        for n, o in zip(sys.argv[1:] or JOBS, ex.map(lambda n: subprocess.run([sys.executable, 'tests/promo.py', '-', n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, LIMIT='900', ENEMIES='1')).stdout, sys.argv[1:] or JOBS)): print('==', n, o[-500:], flush=True)
