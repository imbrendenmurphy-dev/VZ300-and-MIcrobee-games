"""Keep slow art in build/cache until one of the files that draws it changes."""
import glob, hashlib, os, pickle
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(HERE, 'build', 'cache')


def cached(name, files, make):
    h = hashlib.md5()
    for f in files:
        h.update(open(os.path.join(HERE, 'tools', f), 'rb').read())
    fn = os.path.join(DIR, '%s_%s.pkl' % (name, h.hexdigest()[:12]))
    if os.path.exists(fn):
        return pickle.load(open(fn, 'rb'))
    r = make()
    os.makedirs(DIR, exist_ok=True)
    pickle.dump(r, open(fn + '.tmp', 'wb')); os.replace(fn + '.tmp', fn)
    return r
