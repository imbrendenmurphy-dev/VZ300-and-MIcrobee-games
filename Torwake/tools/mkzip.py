"""A zip to unpack onto the SD card: every file with the DOS archive attribute, without which VZDOS does not see it.
py tools/mkzip.py out.zip FOLDER file ..."""
import sys, os, time, zipfile
def make(out, folder, files):
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in files:
            i = zipfile.ZipInfo(folder + '/' + os.path.basename(f), time.localtime(os.path.getmtime(f))[:6]); i.create_system = 0; i.external_attr = 0x20; i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, open(f, 'rb').read())
if __name__ == '__main__': make(sys.argv[1], sys.argv[2], sys.argv[3:]); print(sys.argv[1], '%.1f MB' % (os.path.getsize(sys.argv[1]) / 1e6))
