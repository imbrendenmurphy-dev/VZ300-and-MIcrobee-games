#!/bin/bash
# all the tests at once: bash tests/run.sh   (from the game folder); results in build/t/*.log
mkdir -p build/alone build/empty; cp release/SPILL.VZ build/alone/
mkdir -p build/t; P=$(awk '$2=="pic"{printf "$%04X",strtonum("0x"$1)+1}' build/main.sym); sed -i "s/^poke \$.... 5/poke $P 5/" tests/end.txt
for t in demo slow vz200 play down nofile end; do ../../VZonPC/vzemu.exe tests/$t.txt > build/t/$t.log 2>&1 & done; wait
for t in demo slow vz200 play down nofile end; do echo "== $t"; grep -v "^loaded\|^DOS\|^SD card\|histogram" build/t/$t.log; done
