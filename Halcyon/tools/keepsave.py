"""Take the saved game along into a new version.   py tools/keepsave.py OLD\\HALCYON.DAT NEW\\HALCYON.DAT   (the old file is only read; the saved game is copied into the new one)"""
import sys, mmap
MARK = b'HALCSAVE'
def find(f):
    """where the two copies are: two neighbouring sectors that begin with the mark"""
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); i = m.find(MARK)
    while i >= 0:
        if i % 512 == 0 and m[i + 512:i + 520] == MARK: v = m[i:i + 1536]; m.close(); return i, v
        i = m.find(MARK, i + 1)
    sys.exit('no saved game in ' + f.name)
if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as a, open(sys.argv[2], 'r+b') as b:
        _, old = find(a); at, new = find(b)
        if old[8:10] != new[8:10] and old[9] != new[9] and new[9]: sys.exit('the saved games of these two versions differ: nothing done')
        b.seek(at); b.write(old); print('the saved game is in', sys.argv[2])
