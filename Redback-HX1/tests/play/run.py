"""py tests/play/run.py WORKERS SEEDS SKILL,SKILL... [FLIGHT,...]: every flight for each, one emulator a worker; skips what is in the log already"""
import sys, subprocess, json, os, threading, queue
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); n, seeds, sk = int(sys.argv[1]), sys.argv[2].split(','), sys.argv[3].split(','); fl = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(11); have = set()
if os.path.exists('build/play/%s.jsonl' % os.environ.get('LOG', 'log')): have = {(o['skill'], o['flight'], str(o['seed'])) for o in map(json.loads, open('build/play/%s.jsonl' % os.environ.get('LOG', 'log')))}
q = queue.Queue()
for f in fl:
    for s in sk:
        t = [x for x in seeds if (s, f, x) not in have]
        if t: q.put((s, f, t))
def work():
    while 1:
        try: s, f, t = q.get_nowait()
        except queue.Empty: return
        r = subprocess.run([sys.executable, 'tests/play/bot.py', s, str(f)] + t, capture_output=True, text=True); r.returncode and print('FAILED', s, f, r.stderr[-300:], flush=True)
T = [threading.Thread(target=work) for _ in range(n)]; [x.start() for x in T]; [x.join() for x in T]; print('ALL DONE', flush=True)
