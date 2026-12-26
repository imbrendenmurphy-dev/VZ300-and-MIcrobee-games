#!/bin/bash
# renders the pictures of the sections given, or all: bash tools/render.sh 0 1 ... 18 99     seven shares at a time
cd "$(dirname "$0")/.."
S=${@:-$(seq 0 18) 99}
for s in $S; do for k in 0 1 2 3 4 5 6 7; do echo $s $k; done; done | xargs -P 7 -L 1 sh -c 'SECTION=$0 py tools/pack.py $1'
for s in $S; do SECTION=$s py tools/pack.py join && rm -f build/q${s}_?; done
