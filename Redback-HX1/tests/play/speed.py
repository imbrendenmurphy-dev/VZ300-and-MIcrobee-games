"""What do the particles cost?  The same flights by the same autopilot with them and without (the jump to them made a RET).  py tests/play/speed.py FLIGHT ...   FX=0 without; PROF=1 where the time goes"""
import sys; sys.path[:0] = ['tools', 'tests/play']
from beta import *
for k in map(int, sys.argv[1:]):
    e = go(k); on = os.environ.get('FX', '1') != '0'
    if not on: e.do('poke $E806 $C9')
    e.do('joy 0 1F;joy 1 1F;poke robot 1;poke lives 9;snowreset;tmark nfields;tbusy new.good present')
    if os.environ.get('PROF'): e.do('prof 1')
    e.do('frames %d' % int(os.environ.get('N', 3000))); o = e.do('tstats') + e.do('tbusystats')[:1] + e.do('snow'); o = ' '.join(o)
    import re; print('flight', k + 1, 'particles' if on else 'without  ', re.sub(r'\s+', ' ', o)[:52] + ' ... ' + re.sub(r'\s+', ' ', o)[-75:], flush=True); e.p.stdin.close()
