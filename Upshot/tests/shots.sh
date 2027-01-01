#!/bin/bash
# bash tests/shots.sh : eight screens of each table, from the plunger on -> build/run.png
E=../../VZonPC/vzemu.exe
mkdir -p build/v
for t in 1 2 3; do { cat tests/head.txt; printf 'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %s 8\nframes 150\npeek loaded 1\nscreen build/v/t%sa.png 1\ndown SPACE\nframes 70\nup SPACE\n' $t $t
for k in b c d e f g h; do printf 'frames 60\nscreen build/v/t%s%s.png 1\npeek state 1\npeekw px\npeekw py\n' $t $k; done; echo "peek errors 1"; } > build/t$t.txt; done
for t in 1 2 3; do $E build/t$t.txt > build/t$t.log 2>&1 & done; wait
grep -hE "CRASH|^errors|^loaded [0-9A-F]|^p[xy] " build/t?.log | tr '\n' ' '
py -c "
from PIL import Image
o=Image.new('RGB',(1536,432)); [o.paste(Image.open('build/v/t%d%s.png'%(t,c)).convert('RGB').resize((192,144)),(k*192,(t-1)*144)) for t in (1,2,3) for k,c in enumerate('abcdefgh')]; o.save('build/run.png')"
