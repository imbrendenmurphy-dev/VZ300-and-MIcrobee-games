#!/bin/bash
# bash tests/quick.sh : build the program, then is it in time (all tables), what does it look like (build/run.png)
py build/fixjr.py main reel front 2>/dev/null | grep -i error; py build.py code > build/b.log 2>&1 || { tail -5 build/b.log; tail -3 build/asm.log; exit 1; }; grep "of .* bytes" build/b.log
timeout 110 py tests/games.py ${1:-3000} > build/games.out 2>&1 & for t in 1 2 3; do { sed "s/^tap 1 8/tap $t 8/; s#build/v/g#build/v/g$t#; s#prof.txt#prof$t.txt#" build/t/one.txt; } > build/t/one$t.txt; ../../VZonPC/vzemu.exe build/t/one$t.txt > build/one$t.out & done; wait
grep -hE "^snow:|^work" build/one?.out | cut -c1-170; grep -E "MINE|MARS|BLIZ|late|Err" build/games.out
py -c "
from PIL import Image
o=Image.new('RGB',(1560,588)); [o.paste(Image.open('build/v/g%d%d.png'%(t,k+1)).convert('RGB'),(k*260,(t-1)*196)) for t in (1,2,3) for k in range(6)]; o.save('build/run.png')"
