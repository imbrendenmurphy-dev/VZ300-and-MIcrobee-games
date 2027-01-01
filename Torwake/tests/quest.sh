#!/bin/bash
# the whole quest, in one go and its five parts, then every door and the caves, side by side (PARTS="6 7" for only some): bash tests/quest.sh [extra config line ...]
for i in ${PARTS:-0 1 2 3 4 5 6 7 8}; do rm -f build/t/part$i*; done
for i in ${PARTS:-0 1 2 3 4 5 6 7 8}; do (timeout 170 py tests/bot.py $i "$@" > build/t/part$i.log 2>&1) & done; wait
for i in ${PARTS:-0 1 2 3 4 5 6 7 8}; do echo "== $i"; tail -9 build/t/part$i.log | cut -c1-230; done
